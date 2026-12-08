"""Dars oqimi kontentini to'liq tekshirish (08.12): nusxa baza → kontentni yuklash → har darsni o'quvchi sifatida o'tish.

Ishga tushirish (loyiha papkasidan, Docker Desktop yoqilgan bo'lsin):
    .venv/Scripts/python scripts/oqim_tekshir.py              # app/content/oqim/ dagi hamma mavzular
    .venv/Scripts/python scripts/oqim_tekshir.py 1.1 1.2.1a   # faqat shu mavzular
    .venv/Scripts/python scripts/oqim_tekshir.py --qoldir     # nusxa baza o'chirilmaydi (brauzerda ko'rish uchun:
                                                              #   preview «raqamliMuallim-sinov», 5001-port)

Nima qiladi:
 1. Docker'dagi baza ishlayotganini tekshiradi (to'xtagan bo'lsa — `docker start raqamlimuallim-db-1`).
 2. Ishchi bazadan (`raqamli`) nusxa `raqamli_sinov_tekshiruv` yaratadi (ishchi baza o'zgarmaydi). Ishchi sayt
    (5000-port) ishlab tursa, nusxa olinmaydi — avval uni to'xtating.
 3. Kontentni nusxa bazaga yuklaydi (`flow_content.validate` + `load`).
 4. Tuzilma: har katalog darsida attestatsiya savoli, kamida bitta tur, turda ≥ 6 savol, darsda jami ≥ 10 savol,
    darsda takror matn yo'q.
 5. Ikki yangi sinov o'quvchisi bilan har dars:
    A — attestatsiya savoliga to'g'ri javob → dars o'tilgan, keyingi dars ochiq;
    B — «Bilmayman» → turlar nazariyadan (kirish savolisiz), har bosqichda to'g'ri javob → dars tugaydi → dars testi
        (≥ 3 savol, o'quvchi oqimda ko'rgan savollar yo'q) → 100% → keyingi dars ochiladi; «Takrorlash» → dars
        boshidan, natija tozalangan, yangi test boshqa savollardan.
    Mavzu oxirida — mavzu testi tuziladimi.
 6. Hisobot: har mavzu/dars bo'yicha OK yoki xatolar ro'yxati. Xato bo'lsa chiqish kodi 1.
"""
import os
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")

CONTAINER = "raqamlimuallim-db-1"
COPY = "raqamli_sinov_tekshiruv"
COPY_URL = f"postgresql+psycopg://raqamli:raqamli@localhost:5432/{COPY}"


def sh(*args, check=True):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", check=check)


def psql(sql, db="postgres"):
    return sh("docker", "exec", CONTAINER, "psql", "-U", "raqamli", "-d", db, "-Atc", sql)


def prepare_db():
    state = sh("docker", "inspect", "-f", "{{.State.Running}}", CONTAINER, check=False)
    if state.returncode != 0:
        sys.exit("Docker konteyner topilmadi — Docker Desktop'ni yoqing (docker compose up -d).")
    if state.stdout.strip() != "true":
        print("Baza konteyneri ishga tushirilmoqda…")
        sh("docker", "start", CONTAINER)
        for _ in range(30):
            if sh("docker", "exec", CONTAINER, "pg_isready", "-U", "raqamli", check=False).returncode == 0:
                break
            time.sleep(1)
    busy = psql("select count(*) from pg_stat_activity where datname = 'raqamli' and pid <> pg_backend_pid()").stdout.strip()
    if busy != "0":
        sys.exit("Ishchi bazaga ulanishlar bor (ishchi sayt 5000-portda ishlayaptimi?) — to'xtatib, qayta ishga tushiring.")
    other = psql(f"select count(*) from pg_stat_activity where datname = '{COPY}'").stdout.strip()
    if other not in ("", "0"):
        sys.exit(f"{COPY} bazasidan boshqa tekshiruv foydalanmoqda — u tugagach qayta ishga tushiring "
                 "(ikki tekshiruv bir-birining nusxa bazasini o'chirib yuboradi).")
    psql(f"DROP DATABASE IF EXISTS {COPY} WITH (FORCE)")
    psql(f"CREATE DATABASE {COPY} TEMPLATE raqamli")
    print(f"Nusxa baza tayyor: {COPY}")


# ---------------------------------------------------------------- tekshiruv

class Report:
    def __init__(self):
        self.rows, self.errors = [], 0

    def add(self, where, problems):
        self.rows.append((where, problems))
        self.errors += len(problems)

    def show(self):
        for where, problems in self.rows:
            print(f"{'OK  ' if not problems else 'XATO'} {where}")
            for p in problems:
                print(f"       - {p}")
        print(f"\nJami: {len(self.rows)} tekshiruv, {self.errors} xato.")


def new_user(db, User, tag):
    u = User(role="user", phone=f"+9989{uuid.uuid4().int % 10 ** 8:08d}", email=f"oqim-{tag}-{uuid.uuid4().hex[:8]}@sinov.uz",
             first_name="Sinov", last_name=tag, consent_at=datetime.now(timezone.utc), start_mode="plain")
    u.set_password("parol1234")
    u.set_secret("informatika")
    db.session.add(u)
    db.session.commit()
    return u.id


def right_form(q, lf):
    """Savolga to'g'ri javob formasi (o'quvchi ko'rgandek: son yoki ≤ 3 belgili — ochiq)."""
    from werkzeug.datastructures import MultiDict
    snap = lf._snap(q)
    if snap["type"] == "single":
        return MultiDict({"action": "javob", "v": str(snap["answer"]["keys"][0])})
    if snap["type"] == "multiple":
        return MultiDict([("action", "javob")] + [("v", str(k)) for k in snap["answer"]["keys"]])
    return MultiDict({"action": "javob", "v": str(snap["answer"]["value"])})


def run_lesson(uid, sid, db, Question, lf, MultiDict, ok_att):
    """Darsni o'tish. → (muammolar, ko'rilgan savollar)."""
    problems, shown = [], set()
    v = lf.screen(uid, sid)
    if "att" not in v:
        return ["dars boshida attestatsiya savoli chiqmadi"], shown
    att = lf.attestation(sid)
    if v["question"]["id"] != att.id:
        problems.append("dars boshidagi savol attestatsiya savoli emas")
    shown.add(att.id)
    if ok_att:
        lf.act(uid, sid, right_form(att, lf))
        v = lf.screen(uid, sid)
        if not (v.get("done") and v.get("skipped")):
            problems.append("attestatsiya savoliga to'g'ri javobdan keyin dars o'tilmadi")
        return problems, shown
    lf.act(uid, sid, MultiDict({"action": "javob", "dk": "1"}))
    lf.act(uid, sid, MultiDict({"action": "davom"}))                 # natija ekrani → nazariya
    for _ in range(200):                                             # turlar: har bosqichda to'g'ri javob
        v = lf.screen(uid, sid)
        if v.get("done"):
            break
        if v.get("fb"):
            lf.act(uid, sid, MultiDict({"action": "davom"}))
            continue
        if v["stage"] == 0:
            problems.append(f"{v['pos'] + 1}-tur: dars tushuntirilayotganda kirish savoli chiqdi")
        if v["stage"] in (1, 2):
            if v["stage"] == 1 and not v.get("theory"):
                problems.append(f"{v['pos'] + 1}-tur: nazariya bo'sh")
            lf.act(uid, sid, MultiDict({"action": "davom"}))
            continue
        q = db.session.get(Question, v["question"]["id"])
        shown.add(q.id)
        lf.act(uid, sid, right_form(q, lf))
        if not lf.screen(uid, sid).get("fb", {}).get("ok"):
            problems.append(f"{v['pos'] + 1}-tur: to'g'ri javob noto'g'ri baholandi (savol {q.id})")
    else:
        problems.append("dars oqimi 200 qadamda tugamadi")
    return problems, shown


def pass_test(uid, spec, at, db):
    """Testni hamma savolga to'g'ri javob bilan yakunlash."""
    a = at.create(uid, spec)
    snaps = at._snapshots(a)
    ans = []
    for pos in at.active_positions(a):
        snap = snaps[pos][0]
        val = snap["answer"]["keys"] if snap["type"] == "multiple" else (
            snap["answer"]["keys"][0] if snap["type"] == "single" else snap["answer"].get("value"))
        ans.append({"pos": pos, "v": val, "dk": 0, "at": 1})
    at.save_answers(a, ans)
    at.finish(a)
    db.session.commit()
    return a


def check_topic(code, rep):
    from sqlalchemy import func, select
    from werkzeug.datastructures import MultiDict

    from app.extensions import db
    from app.models import ProblemType, Question, Subtopic, TestAttempt, Topic, UserTopicProgress
    from app.models.users import User
    from app.services import attempts as at
    from app.services import flow_content as fc
    from app.services import lesson_flow as lf
    from app.services import progress
    from app.services import test_builder as tb

    doc = fc.read(code)
    errs = fc.validate(doc)
    rep.add(f"{code}: kontent fayli", errs)
    if errs:
        return
    r = fc.load(doc)
    print(f"{code}: yuklandi — {r}")
    topic = db.session.scalar(select(Topic).where(Topic.code == code))
    if topic is None:
        rep.add(f"{code}: mavzu", ["katalogda bunday mavzu yo'q"])
        return
    lessons = db.session.scalars(select(Subtopic).where(Subtopic.topic_id == topic.id, Subtopic.code.not_like("%.K"))
                                 .order_by(Subtopic.position, Subtopic.id)).all()
    in_file = {d["kod"] for d in doc["darslar"]}
    missing = [s.code for s in lessons if s.code not in in_file]
    rep.add(f"{code}: katalog darslari ({len(lessons)})", [f"faylda yo'q dars: {m}" for m in missing])

    ua, ub = new_user(db, User, "a"), new_user(db, User, "b")
    for sub in lessons:
        if sub.code not in in_file:
            continue
        problems = []
        types = lf.types_of(sub.id)
        if not types:
            problems.append("masala turi yo'q")
        total = 0
        for t in types:
            n = db.session.scalar(select(func.count()).select_from(Question).where(Question.ptype_id == t.id, Question.status == "approved"))
            total += n
            if n < 6:
                problems.append(f"«{t.title}»: {n} savol (kamida 6)")
        # Oqim (~4) + dars testi (3) + takrorlashdagi boshqa test (3) + mavzu testi (1) — darsda jami kamida 10 savol (08.12)
        if types and total < 10:
            problems.append(f"darsda jami {total} savol (kamida 10: oqim, dars testi, takrorlash testi, mavzu testi)")
        rows = db.session.execute(select(Question.text, Question.data).where(Question.subtopic_id == sub.id, Question.status == "approved",
                                                                             Question.sig.like("oqim:%"))).all()
        # Kod/sxema bilan berilgan savollarda bir xil savol matni (masalan, «Dastur natijasini aniqlang.») — oddiy hol
        texts = [(r.text, str((r.data or {}).get("code") or (r.data or {}).get("scratch") or (r.data or {}).get("logo") or "")) for r in rows]
        dup = {x[0] for x in texts if texts.count(x) > 1}
        if dup:
            problems.append(f"takror matn: {sorted(dup)[:2]}")
        # A yo'li
        pa, _ = run_lesson(ua, sub.id, db, Question, lf, MultiDict, ok_att=True)
        problems += [f"A: {p}" for p in pa]
        prow = db.session.get(UserTopicProgress, (ua, topic.id))
        if sub.id not in progress.skipped(prow):
            problems.append("A: dars «o'tilgan» belgisi qo'yilmadi")
        # B yo'li
        pb, shown = run_lesson(ub, sub.id, db, Question, lf, MultiDict, ok_att=False)
        problems += [f"B: {p}" for p in pb]
        if not pb:
            try:
                spec = tb.build(ub, "lesson", subtopic_id=sub.id)
                ids = [p.question_id for p in spec.parts[0]]
                if len(ids) < 3:
                    problems.append(f"B: dars testida {len(ids)} savol (kamida 3)")
                if set(ids) & shown:
                    problems.append("B: dars testida oqimda ko'rilgan savol bor")
                a = pass_test(ub, spec, at, db)
                if (a.score_pct or 0) < 100:
                    problems.append(f"B: to'g'ri javoblar bilan dars testi {a.score_pct}%")
                first = set(ids)
                lf.restart(ub, sub.id)
                if db.session.scalar(select(func.count()).select_from(TestAttempt).where(
                        TestAttempt.user_id == ub, TestAttempt.subtopic_id == sub.id)):
                    problems.append("B: «Takrorlash»dan keyin eski test natijasi qoldi")
                st = lf.state(ub, sub.id)
                if (st.type_pos, st.stage, st.done) != (0, 1, False):
                    problems.append("B: «Takrorlash» darsni nazariyadan ochmadi")
                st.done = True                               # dars qayta o'qilgan deb — yangi test boshqa savollardan
                db.session.commit()
                spec = tb.build(ub, "lesson", subtopic_id=sub.id)
                if {p.question_id for p in spec.parts[0]} & first:
                    problems.append("B: takrorlashdan keyingi testda oldingi savollar bor")
                pass_test(ub, spec, at, db)                  # keyingi dars ochilishi uchun
            except tb.Unavailable as e:
                problems.append(f"B: dars testi tuzilmadi: {e}")
        rep.add(f"{code} / {sub.code} {sub.title}", problems)
    try:
        spec = tb.build(ub, "topic", topic_id=topic.id)
        rep.add(f"{code}: mavzu testi ({len(spec.parts[0])} savol)", [] if spec.parts[0] else ["mavzu testi bo'sh"])
    except tb.Unavailable as e:
        rep.add(f"{code}: mavzu testi", [str(e)])


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    keep = "--qoldir" in sys.argv
    from app.services import flow_content as fc
    codes = args or sorted(p.stem for p in fc.DIR.glob("*.json"))
    prepare_db()
    os.environ["DATABASE_URL"] = COPY_URL
    os.environ.setdefault("FLASK_RUN_FROM_CLI", "true")
    from app import create_app
    app = create_app()
    rep = Report()
    with app.app_context():
        for code in codes:
            try:
                check_topic(code, rep)
            except Exception as e:                                    # skript to'xtamasin — xato hisobotga
                from app.extensions import db
                db.session.rollback()
                rep.add(f"{code}: kutilmagan xato", [f"{type(e).__name__}: {e}"])
        from app.extensions import db
        db.session.remove()
        db.engine.dispose()
    rep.show()
    if not keep:
        psql(f"DROP DATABASE IF EXISTS {COPY} WITH (FORCE)")
        print("Nusxa baza o'chirildi.")
    else:
        print(f"Nusxa baza qoldirildi: {COPY} (preview «raqamliMuallim-sinov», 5001-port; ishdan keyin o'chiring).")
    sys.exit(1 if rep.errors else 0)


if __name__ == "__main__":
    main()

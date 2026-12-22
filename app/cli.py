"""Buyruqlar: `flask namuna-foydalanuvchilar` — ishlab chiqish uchun uchta namunaviy akkaunt.

| Rol       | Login                        | Parol     | Maxfiy so'z |
|-----------|------------------------------|-----------|-------------|
| o'qituvchi| +998901234567                | parol1234 | informatika |
| ekspert   | ekspert@raqamlimuallim.uz    | parol1234 | informatika |
| admin     | admin@raqamlimuallim.uz      | parol1234 | informatika |
"""
import json
from pathlib import Path

import click

DEMO_PASSWORD = "parol1234"
DEMO_SECRET = "informatika"

DEMO_USERS = [
    {"role": "user", "phone": "+998901234567", "email": "dilnoza.k@maktab.uz",
     "first_name": "Dilnoza", "last_name": "Karimova", "region": "Toshkent shahri"},
    {"role": "expert", "phone": "+998931234545", "email": "ekspert@raqamlimuallim.uz",
     "first_name": "Zuhra", "last_name": "Qodirova"},
    {"role": "admin", "phone": "+998971234510", "email": "admin@raqamlimuallim.uz",
     "first_name": "Aziz", "last_name": "Rahimov"},
]


def demo_user(role: str):
    """Shu roldagi namunaviy foydalanuvchi (bo'lmasa yaratiladi)."""
    from datetime import datetime, timezone

    from .extensions import db
    from .models.users import User

    data = next(d for d in DEMO_USERS if d["role"] == role)
    user = db.session.scalar(db.select(User).where(User.phone == data["phone"]))
    if user is None:
        user = User(**data, consent_at=datetime.now(timezone.utc), start_mode="plain" if role == "user" else None)
        user.set_password(DEMO_PASSWORD)
        user.set_secret(DEMO_SECRET)
        db.session.add(user)
        db.session.commit()
    return user


SEED_CONTENT = Path(__file__).parent / "seed" / "namuna_kontent.json"


def init_app(app):
    @app.cli.command("kontent-yuklash")
    @click.argument("fayl", required=False, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--holat", default=None, type=click.Choice(["draft", "review", "approved"]),
                  help="Yangi savollar holati. Standart: o'z faylingiz uchun review, namunaviy kontent uchun approved.")
    def load_content(fayl, holat):
        """JSON fayldan kurs, mavzular, dars bloklari va savollarni yuklaydi (fayl berilmasa — namunaviy kontent).

        Avval butun fayl tekshiriladi: xato bo'lsa hech narsa yozilmaydi. Qayta yuklash takrorlamaydi."""
        from .services.content_import import ContentError, load
        path = fayl or SEED_CONTENT
        try:
            doc = json.loads(path.read_text(encoding="utf-8-sig"))   # -sig: Windows muharrirlari qo'shadigan BOM
        except json.JSONDecodeError as e:
            raise click.ClickException(f"{path.name}: JSON xatosi, {e.lineno}-qator: {e.msg}")
        try:
            r = load(doc, status=holat or ("approved" if fayl is None else "review"))
        except ContentError as e:
            for err in e.errors[:50]:
                click.echo(f"  - {err}", err=True)
            raise click.ClickException(f"{path.name}: {len(e.errors)} ta xato, bazaga hech narsa yozilmadi")
        c = r.created
        click.echo(f"Yangi: {c['sections']} bo'lim, {c['topics']} mavzu, {c['subtopics']} dars, "
                   f"{c['blocks']} blok, {c['questions']} savol. Avval bor bo'lgani uchun o'tkazilgan savollar: "
                   f"{r.skipped_questions}.")

    @app.cli.command("oqim-yuklash")
    @click.argument("mavzular", nargs=-1)
    def load_flow(mavzular):
        """Dars oqimi kontenti (masala turlari, dars rejasi 06.12): app/content/oqim/<mavzu>.json. Mavzu berilmasa — hammasi.

        Avval fayl tekshiriladi: xato bo'lsa shu mavzu yozilmaydi. Qayta yuklash xavfsiz (o'zgargan savol — yangi versiya)."""
        from .services import flow_content as fc
        codes = mavzular or sorted(p.stem for p in fc.DIR.glob("*.json"))
        for code in codes:
            try:
                r = fc.load(fc.read(code))
            except FileNotFoundError:
                raise click.ClickException(f"{code}: fayl yo'q ({fc.DIR})")
            except fc.FlowError as e:
                for err in e.errors[:50]:
                    click.echo(f"  - {err}", err=True)
                raise click.ClickException(f"{code}: {len(e.errors)} ta xato, bazaga yozilmadi")
            click.echo(f"{code}: {r['turlar']} tur, yangi savol {r['savollar']}, yangilangan {r['yangilandi']}, arxivlangan {r['arxivlandi']}")
        from .extensions import db
        from .services import content_editor as ce
        b = ce.types_to_blocks()                      # 20.12: yangi turlar nazariyasi — dars matniga (bor bloklar tegilmaydi)
        db.session.commit()
        if b["turlar"]:
            click.echo(f"dars matniga: {b['turlar']} tur, {b['bloklar']} blok")

    @app.cli.command("dars-matn-yuklash")
    @click.argument("mavzular", nargs=-1)
    def load_lesson_text(mavzular):
        """Dars matni (20.12): app/content/dars_matn/<mavzu>.json → darsning boshiga bloklar. Mavzu berilmasa — hammasi.
        Avval fayl tekshiriladi; ekspert tahrirlagan darslar o'tkazib yuboriladi."""
        from .extensions import db
        from .services import lesson_text as lt
        codes = mavzular or sorted(p.stem for p in lt.DIR.glob("*.json"))
        for code in codes:
            try:
                r = lt.load(lt.read(code))
            except FileNotFoundError:
                raise click.ClickException(f"{code}: fayl yo'q ({lt.DIR})")
            except lt.LessonTextError as e:
                db.session.rollback()
                for err in e.errors[:50]:
                    click.echo(f"  - {err}", err=True)
                raise click.ClickException(f"{code}: {len(e.errors)} ta xato, bazaga yozilmadi")
            db.session.commit()
            skip = f", ekspert tahrirlagani uchun o'tkazildi: {', '.join(r['otkazildi'])}" if r["otkazildi"] else ""
            click.echo(f"{code}: {r['darslar']} dars, {r['bloklar']} blok{skip}")

    @app.cli.command("nazariya-bloklarga")
    @click.option("--sinov", is_flag=True, help="Faqat sanaydi, bazaga yozmaydi")
    def theory_to_blocks(sinov):
        """20.12: masala turlarining nazariyasini «Dars matni» bloklariga aylantiradi (qayta ishga tushirish xavfsiz)."""
        from .extensions import db
        from .services import content_editor as ce
        r = ce.types_to_blocks()
        click.echo(f"darslar {r['darslar']}, turlar {r['turlar']}, bloklar {r['bloklar']}" + (" (sinov — yozilmadi)" if sinov else ""))
        if sinov:
            db.session.rollback()
        else:
            db.session.commit()

    @app.cli.command("y2-yuklash")
    def load_y2():
        """Attestatsiya testining Y2 (moslashtirish) savollari: app/content/y2.json (scripts/y2_moslashtirish.py, 09.12).
        Avval hammasi tekshiriladi; qayta yuklash xavfsiz (o'zgargan savol — yangi versiya, fayldan chiqqani arxivlanadi)."""
        import json
        from pathlib import Path

        from sqlalchemy import select

        from .extensions import db
        from .models import Question, Subtopic
        from .services import question_bank as qb
        from .services.content_import import check_question
        items = json.loads((Path(app.root_path) / "content" / "y2.json").read_text(encoding="utf-8"))["savollar"]
        from .services import structure
        subs, skip = structure.lesson_ids()               # ekspert o'chirgan dars — savollari ko'chgan darsga (19.12)
        items = [q for q in items if q["dars"] not in skip]
        errs = [f"{q['sig']}: {e}" for q in items for e in check_question(q)] +                [f"{q['sig']}: katalogda yo'q dars {q['dars']}" for q in items if q["dars"] not in subs]
        if errs:
            for e in errs[:30]:
                click.echo(f"  - {e}", err=True)
            raise click.ClickException(f"{len(errs)} ta xato, bazaga yozilmadi")
        new = changed = 0
        for q in items:
            have = db.session.scalar(select(Question).where(Question.sig == q["sig"]))
            before = have.version if have is not None else None
            payload = {"subtopic_id": subs[q["dars"]], "type": "matching", "difficulty": q["difficulty"], "text": q["text"],
                       "data": q["data"], "answer": q["answer"], "explanation": q["explanation"], "time_limit_s": None}
            row = qb.save(payload, None, have.id if have is not None else None, status="approved", commit=False)
            if have is None:
                row.source, row.sig = "ai", q["sig"]
                new += 1
            elif row.version != before:
                changed += 1
        sigs = {q["sig"] for q in items}
        gone = [q for q in db.session.scalars(select(Question).where(Question.sig.like("y2:%"), Question.status != "archived"))
                if q.sig not in sigs]
        for q in gone:
            q.status = "archived"
        db.session.commit()
        click.echo(f"Y2: {len(items)} savol — yangi {new}, yangilangan {changed}, arxivlangan {len(gone)}")

    @app.cli.command("namuna-yuklash")
    def load_samples():
        """Namunaviy attestatsiya savollari (18.12): app/content/namuna_2026.json (scripts/namuna_2026.py) → mos darsga,
        TASDIQLANMAGAN holda (ekspert dars sahifasida tasdiqlaydi yoki o'chiradi), masala turi o'xshashlik bilan.
        Darsda deyarli bir xil savol bo'lsa o'tkaziladi; qayta yuklash xavfsiz (sig «namuna26:<id>» bo'lsa — o'tkaziladi)."""
        import json
        from pathlib import Path

        from sqlalchemy import select

        from .extensions import db
        from .models import Question, QuestionVersion, Subtopic
        from .services import ai_drafts, att_intake
        from .services.content_import import check_question
        items = json.loads((Path(app.root_path) / "content" / "namuna_2026.json").read_text(encoding="utf-8"))
        from .services import structure
        subs, skip = structure.lesson_ids()               # ekspert o'chirgan dars — savollari ko'chgan darsga (19.12)
        items = [it for it in items if it["dars"] not in skip]
        rep = {"yangi": 0, "bor": 0, "oxshash": 0, "turga": 0, "xato": 0}
        grams: dict[int, list] = {}
        tcache: dict = {}
        for it in items:
            sig = f"namuna26:{it['id']}"
            sid = subs.get(it["dars"])
            q = {"type": "single", "difficulty": it["difficulty"], "text": it["text"],
                 "data": {**it["data"], "steps": it["qadamlar"], "manba": it["manba"]}, "answer": it["answer"],
                 "explanation": it["explanation"]}
            if sid is None or check_question(q):
                click.echo(f"  - {it['id']}: {'dars yo‘q' if sid is None else check_question(q)}", err=True)
                rep["xato"] += 1
                continue
            if db.session.scalar(select(Question.id).where(Question.sig == sig)):
                rep["bor"] += 1
                continue
            g = ai_drafts._grams(q["text"], q["data"])
            if any(ai_drafts.similar(g, k) >= ai_drafts.SIMILAR for k in ai_drafts._known(sid, grams)):
                rep["oxshash"] += 1
                continue
            ai_drafts._known(sid, grams).append(g)
            pt, _score = att_intake.classify(sid, g, tcache)
            if pt is None:                       # o'xshashi past — eng yaqin tur (bo'lmasa darsning birinchi turi); ekspert tuzatadi
                types = att_intake._type_grams(sid, tcache)
                pt = max(types, key=lambda t: max((ai_drafts.similar(g, x) for x in types[t]), default=0.0), default=None)
            row = Question(subtopic_id=sid, ptype_id=pt, source="import", status="review", sig=sig, **q)
            db.session.add(row)
            db.session.flush()
            db.session.add(QuestionVersion(question_id=row.id, version=1, change_note="namuna 2026"))
            rep["yangi"] += 1
            rep["turga"] += pt is not None
        db.session.commit()
        click.echo(f"Namunaviy savollar: yangi {rep['yangi']} (turga biriktirilgan {rep['turga']}), bor {rep['bor']}, "
                   f"o'xshashi bor {rep['oxshash']}, xato {rep['xato']}")

    @app.cli.command("qoshimcha-yuklash")
    def load_extra():
        """Qo'shimcha savollar: app/content/qoshimcha.json (scripts/ys — kurs uy vazifalari, 09.12) → dars turiga, tasdiqlangan.
        Darsda deyarli bir xil savol bo'lsa (trigram ≥ 0,9) o'tkaziladi; qayta yuklash xavfsiz, fayldan chiqqani arxivlanadi."""
        import json
        from pathlib import Path

        from sqlalchemy import select

        from .extensions import db
        from .models import ProblemType, Question, Subtopic
        from .services import ai_drafts
        from .services import question_bank as qb
        from .services.content_import import check_question
        items = json.loads((Path(app.root_path) / "content" / "qoshimcha.json").read_text(encoding="utf-8"))["savollar"]
        from .services import structure
        subs, skip = structure.lesson_ids()               # ekspert o'chirgan dars — savollari ko'chgan darsga (19.12)
        items = [q for q in items if q["dars"] not in skip]
        errs = [f"{q['sig']}: {e}" for q in items for e in check_question(q)] +                [f"{q['sig']}: katalogda yo'q dars {q['dars']}" for q in items if q["dars"] not in subs]
        if errs:
            for e in errs[:30]:
                click.echo(f"  - {e}", err=True)
            raise click.ClickException(f"{len(errs)} ta xato, bazaga yozilmadi")
        types: dict[int, list[int]] = {}
        for pid, sid in db.session.execute(select(ProblemType.id, ProblemType.subtopic_id)
                                           .order_by(ProblemType.subtopic_id, ProblemType.position, ProblemType.id)):
            types.setdefault(sid, []).append(pid)
        grams: dict[int, list] = {}
        rep = {"yangi": 0, "yangilangan": 0, "oxshash": 0}
        for q in items:
            sid = subs[q["dars"]]
            have = db.session.scalar(select(Question).where(Question.sig == q["sig"]))
            if have is None:
                g = ai_drafts._grams(q["text"], q.get("data"))
                if any(ai_drafts.similar(g, k) >= ai_drafts.SIMILAR for k in ai_drafts._known(sid, grams)):
                    rep["oxshash"] += 1
                    continue
                ai_drafts._known(sid, grams).append(g)
            before = have.version if have is not None else None
            payload = {"subtopic_id": sid, "type": q["type"], "difficulty": q["difficulty"], "text": q["text"],
                       "data": {**q["data"], "manba": q.get("manba")}, "answer": q["answer"], "explanation": q.get("explanation"),
                       "time_limit_s": None}
            row = qb.save(payload, None, have.id if have is not None else None, status="approved", commit=False)
            pts = types.get(sid) or []
            row.ptype_id = pts[min(q.get("tur") or 0, len(pts) - 1)] if pts else None
            if have is None:
                row.source, row.sig = "import", q["sig"]
                rep["yangi"] += 1
            elif row.version != before:
                rep["yangilangan"] += 1
        sigs = {q["sig"] for q in items}
        gone = [q for q in db.session.scalars(select(Question).where(Question.sig.like("ys:%"), Question.status != "archived"))
                if q.sig not in sigs]
        for q in gone:
            q.status = "archived"
        db.session.commit()
        click.echo(f"Qo'shimcha: {len(items)} savol — yangi {rep['yangi']}, yangilangan {rep['yangilangan']}, "
                   f"o'xshashi bor (o'tkazildi) {rep['oxshash']}, arxivlangan {len(gone)}")

    @app.cli.command("katalog-yuklash")
    @click.option("--versiya", default="2025", help="ai_service/spetsifikatsiya/<versiya>.json va darslar-<versiya>.json")
    @click.option("--eskilarini-almashtirish", "replace", is_flag=True,
                  help="Katalogda yo'q mavzu va darslarni o'chirish; savollar mos darsga ko'chadi.")
    def load_catalog(versiya, replace):
        """Sayt mavzularini spetsifikatsiya va darslar katalogidan yaratadi yoki yangilaydi (13e): bo'lim → bosh mavzu →
        dars. Avval pg_dump bilan zaxira oling."""
        from sqlalchemy import select

        from .extensions import db
        from .models import Course
        from .services import spec_catalog
        course = db.session.scalar(select(Course).order_by(Course.id))
        if course is None:
            raise click.ClickException("Kurs yo'q: avval `flask kontent-yuklash`")
        lessons = spec_catalog.load_lessons(versiya)
        try:
            made = spec_catalog.sync(course, spec_catalog.load_catalog(versiya), lessons)
            moved = spec_catalog.replace_old(lessons) if replace else None
        except spec_catalog.CatalogError as e:
            db.session.rollback()
            raise click.ClickException(str(e))
        db.session.commit()
        click.echo(f"Yangi: {made['sections']} bo'lim, {made['topics']} mavzu, {made['subtopics']} dars.")
        if moved:
            d = moved["deleted"]
            click.echo(f"O'chirildi: {d['sections']} bo'lim, {d['topics']} mavzu, {d['subtopics']} dars. "
                       f"Darsga ko'chirildi: {moved['questions']} savol, {moved['generators']} qo'shimcha generator.")

    @app.cli.command("eski-testlarni-siqish")
    def compress_attempts():
        """7 kundan eski yakunlangan testlarni siqadi: natijalar saqlanadi, joy kamayadi. Takroriy ishga tushirish xavfsiz."""
        from .services.archive import compress_old
        click.echo(f"Siqilgan urinishlar: {compress_old()}")

    @app.cli.command("telegram-ulash")
    @click.argument("manzil")
    def telegram_connect(manzil):
        """Webhook'ni ulaydi: Telegram xabarlarni https://<manzil>/telegram/webhook ga yuboradi."""
        from flask import current_app

        from .services import telegram as tg
        if not current_app.config.get("TELEGRAM_BOT_TOKEN"):
            raise click.ClickException(".env da TELEGRAM_BOT_TOKEN yo'q")
        if not manzil.startswith("https://"):
            raise click.ClickException("Telegram faqat https manzilga yuboradi")
        tg.api("setWebhook", url=manzil.rstrip("/") + "/telegram/webhook", secret_token=tg.webhook_secret(),
               allowed_updates=["message", "callback_query"], drop_pending_updates=True)
        me = tg.api("getMe")
        click.echo(f"Ulandi: @{me['username']}")

    @app.cli.command("telegram-tinglash")
    def telegram_poll():
        """Ishlab chiqish uchun: webhook'siz, Telegram'dan xabarlarni o'zi so'raydi (Ctrl+C — to'xtatish)."""
        from flask import current_app

        from .extensions import db
        from .services import jobs, telegram as tg
        if not current_app.config.get("TELEGRAM_BOT_TOKEN"):
            raise click.ClickException(".env da TELEGRAM_BOT_TOKEN yo'q")
        tg.api("deleteWebhook")
        me = tg.api("getMe")
        click.echo(f"@{me['username']} tinglanmoqda. Botga yozing; to'xtatish — Ctrl+C")
        offset = 0
        while True:
            try:
                updates = tg.api("getUpdates", offset=offset, timeout=10, allowed_updates=["message", "callback_query"])
            except jobs.Retry:
                continue
            for u in updates:
                offset = u["update_id"] + 1
                tg.handle(u)
            jobs.run_due(jobs.FAST)                      # javoblar darhol (worker'ni kutmasdan)
            db.session.remove()

    @app.cli.command("email-sinov")
    @click.argument("manzil")
    def mail_test(manzil):
        """SMTP sozlamasini tekshiradi: shu manzilga sinov xati yuboradi (navbatsiz, darhol)."""
        from .services import jobs, mail
        if not mail.configured():
            raise click.ClickException(".env da SMTP_HOST yoki SMTP_FROM yo'q")
        try:
            mail.send(mail.build(manzil, "raqamliMuallim: sinov xati", "Email sozlamasi ishlayapti."))
        except (jobs.Fatal, mail.MailError) as e:
            raise click.ClickException(f"Yuborilmadi: {e}") from None
        click.echo(f"Yuborildi: {manzil}")

    @app.cli.command("cheklovlarni-tozalash")
    def clear_limits():
        """Kirish va kod urinishlari hisobini tozalaydi (bloklanib qolgan foydalanuvchi uchun)."""
        from .services.limits import clear_all
        click.echo(f"O'chirildi: {clear_all()}")

    @app.cli.command("namuna-foydalanuvchilar")
    def seed_demo_users():
        """O'qituvchi, ekspert va admin namunaviy akkauntlarini yaratadi (bor bo'lsa tegmaydi)."""
        for d in DEMO_USERS:
            u = demo_user(d["role"])
            click.echo(f"{u.role:7} {u.email or u.phone}  (parol: {DEMO_PASSWORD})")

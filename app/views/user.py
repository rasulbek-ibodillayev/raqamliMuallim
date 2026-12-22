from flask import Blueprint, render_template, request, url_for
from flask_babel import gettext as _

from .. import mock as m
from . import account
from ..forms import OBJECTION_REASONS, REGIONS, check_district, field, required, respond, validate

bp = Blueprint("user", __name__, url_prefix="/app")


@bp.app_template_global()
def lesson_links(rows) -> dict:
    """{kichik mavzu: dars havolasi} — xato javob berilgan savoldan o'z darsiga o'tish (talab 06.12). Dars oqimi bo'lsa —
    darsning materiali (22.12: testi emas, lesson_material), bloklari bo'lsa — dars sahifasidagi o'sha dars, aks holda mavzu sahifasi; nashr qilinmagan mavzu — yo'q."""
    from sqlalchemy import select

    from ..extensions import db
    from ..models import ContentBlock, Subtopic, Topic
    from ..services import lesson_flow as lf
    sids = {r["sid"] for r in rows if r.get("sid")}
    if not sids:
        return {}
    tids = dict(db.session.execute(select(Subtopic.id, Subtopic.topic_id).join(Topic, Topic.id == Subtopic.topic_id)
                                   .where(Subtopic.id.in_(sids), Topic.is_published.is_(True))).all())
    flow = lf.with_flow(list(tids))
    blocks = set(db.session.scalars(select(ContentBlock.subtopic_id).where(ContentBlock.subtopic_id.in_(list(tids)),
                                                                          ContentBlock.is_active.is_(True)).distinct()))
    return {sid: url_for("user.lesson_material", sid=sid) if sid in flow
            else url_for("user.lesson_topic", topic_id=tid, _anchor=f"k{sid}") if sid in blocks
            else url_for("user.lesson_topic", topic_id=tid) for sid, tid in tids.items()}


def _recommended():
    from flask_login import current_user

    from ..services import catalog
    rows = catalog.recommended_lessons(current_user.id)
    for r in rows:
        r["url"] = (url_for("user.lesson_topic", topic_id=r["topic_id"], qayta=r["rid"], _anchor=f"k{r['sid']}") if r["has_lesson"]
                    else url_for("user.lesson_topic", topic_id=r["topic_id"]))
    return rows


def _plan_urls(p):
    """Reja elementlariga havolalar (servis URL bilmaydi). Masala turlari bor dars (dars oqimi) — oqim sahifasiga."""
    from ..services import lesson_flow as lf
    flow = lf.with_flow(x["id"] for t in p.topics for x in t["lessons"])
    for t in p.topics:
        if any(x["id"] in flow for x in t["lessons"]):
            t["has_lesson"] = True
        base = url_for("user.lesson_topic" if t["has_lesson"] else "user.topic", topic_id=t["id"])
        t["url"], t["test_url"] = base, url_for("test.question", turi="mavzu", mavzu=t["id"])
        # «Qayta o'zlashtirish» havolalari: ?qayta=<natija> — darsda rejim yana so'raladi (Tuzatish 02.12)
        t["relearn_url"] = (url_for("user.lesson_topic", topic_id=t["id"], qayta=t["test"]["rid"]) if t["has_lesson"] and t["test"]
                            else base)
        for x in t["lessons"]:
            x["url"] = f"{base}#k{x['id']}" if x["has_blocks"] else base
            x["relearn_url"] = (url_for("user.lesson_topic", topic_id=t["id"], qayta=x["rid"], _anchor=f"k{x['id']}")
                                if x["has_blocks"] and x.get("rid") else x["url"])
            x["test_url"] = url_for("test.question", turi="dars", dars=x["id"]) if x["testable"] else None
            if x["id"] in flow:                      # dars oqimi: dars — kirish savoli, nazariya, mashq, oxirida test
                x["flow"], x["has_blocks"] = True, True
                x["url"] = x["relearn_url"] = url_for("user.lesson_flow", sid=x["id"])
    from .test import SLUG_OF
    for i in [*p.items, *p.interims, p.monthly, p.daily, p.final]:
        if i and i["kind"] == "test":
            i["url"] = url_for("user.control") if i["type"] == "interim" else url_for("test.question", turi=SLUG_OF[i["type"]])
    return p


def _my_plan():
    from flask_login import current_user

    from ..services import plan as pl
    from .test import weekly_open
    return _plan_urls(pl.build(current_user, sunday=weekly_open()))


def _item_url(i) -> str:
    from .test import SLUG_OF
    if i.get("rid") and i.get("done"):
        return url_for("user.result_detail", rid=i["rid"])
    if i.get("test") == "interim":
        return url_for("user.control")
    if i.get("test"):
        return url_for("test.question", turi=SLUG_OF[i["test"]])
    if i.get("topic_test"):
        return i["topic_test"]["test_url"]
    if i.get("kind") == "topic_test":
        return i["topic"]["test_url"]
    if i.get("lesson"):
        return i["lesson"]["url"] if i["lesson"]["has_blocks"] or not i["lesson"]["test_url"] else i["lesson"]["test_url"]
    return url_for("user.results")


def _sample(*names) -> bool:
    """/ekranlar namunasi: faqat ishlab chiqishda va shu parametrlardan biri berilganda."""
    from .test import is_dev
    return is_dev() and any(n in request.args for n in ("namuna", *names))


@bp.get("/")
def home():
    import random

    from flask import session
    from flask_login import current_user

    from ..services import plan as pl
    # Motivatsion so'z har kirishda yangidan tanlanadi (kirishda sessiyadan o'chiriladi)
    if "motto" not in session:
        session["motto"] = random.randrange(len(m.MOTTOS))
    motto = m.MOTTOS[session["motto"] % len(m.MOTTOS)]
    # Diagnostika taklifi (qabul qilish yoki rad etish) — namunadan ham oldin: yangi o'qituvchi uni albatta ko'rsin
    if current_user.starting:
        return diagnostic()
    notice_6m = session.pop("notice_6m", False)
    if _sample("holat", "yangi", "qadam", "dam", "pwa"):
        return render_template("user/home.html", motto=motto, recommended=_recommended(), notice_6m=notice_6m, **_sample_home())
    p = _my_plan()
    _came_from("reja")
    nx = pl.next_step(p)
    nx["url"] = _item_url(nx)
    today = pl.today_items(p)
    for i in today:
        i["url"] = _item_url(i)
    new_user = not p.has_results and p.current is not None
    steps, done_steps = _onboarding(p) if new_user else ([], 0)
    return render_template("user/home.html", motto=motto, r=pl.readiness(current_user, p), rstate=m.READINESS_STATE, nx=nx,
                           today=today, today_sub=p.current["name"] if p.current else None, onboarding=steps,
                           done_steps=done_steps, new_user=new_user, recommended=_recommended(), notice_6m=notice_6m)


def _onboarding(p):
    """Yangi foydalanuvchi: 3 qadam. Uchinchisi bajarilgach (dars testi) yo'riqnoma o'rniga reja chiqadi."""
    from flask_login import current_user

    from ..services import attempts as at
    from ..services import catalog
    lesson = p.current["lessons"][0]
    steps = [{"title": _("Birinchi darsni o‘qing"), "url": lesson["url"],
              "sub": _("≈ %(m)s daqiqa · rejangizdagi birinchi mavzu", m=lesson["min"])},
             {"title": _("Birinchi dars testini topshiring"), "url": lesson["test_url"] or lesson["url"],
              "sub": _("≈ 3 daqiqa · 3 savol")}]
    if current_user.start_mode == "plain":                       # diagnostikadan voz kechgan: umumiy rejadan
        return steps, 0
    pending = _diag_pending()
    minutes = catalog.diagnostic_estimate()[1]
    return [{"title": _("Diagnostikadan o‘ting"), "url": pending["url"] if pending else url_for("user.diagnostic"),
             "sub": _("≈ %(m)s daqiqa · bilgan mavzularingizni aniqlaymiz", m=minutes)}] + steps, 0 if pending else 1


def _sample_home():
    """/ekranlar uchun namunaviy bosh sahifa: ?holat=davom|tugadi|nazorat, ?yangi=1&qadam=n."""
    state = request.args.get("holat", "davom")
    nx = {
        "davom": (_("Darsni davom ettirish"), "Python: shart operatorlari", "Dasturlash · 2 / 4 dars", 60,
                  "«elif zanjiri» dars testida natija 40%. Darsni takrorlab, testni qayta topshiring.", url_for("user.lesson"), 12),
        "tugadi": (_("Keyingi mavzu"), "Python: sikllar (for, while)", "Dasturlash · 0 / 3 dars", 0,
                   "Yangi mavzu. Birinchi dars — «for sikli».", url_for("user.lesson"), 45),
        "nazorat": (_("Majburiy nazorat testini boshlash"), "Oraliq sinov testi: 4–6 mavzular", "3 bosqich: oson → o‘rta → qiyin", 0,
                    "Navbatdagi mavzuga o‘tishdan oldin shu test topshiriladi.", url_for("user.control", namuna=1), 35),
    }
    label, title, sub, pct, text, url, mins = nx.get(state, nx["davom"])
    today = [dict(t, url=url_for(t["endpoint"], **(t.get("args") or {})))
             for t in list(m.TODAY) + ([m.TODAY_CONTROL] if state == "nazorat" else [])]
    steps = [dict(x, url=url_for(x["endpoint"], **(x.get("args") or {}))) for x in m.ONBOARDING]
    return {"r": {**m.READINESS, "pos": 88}, "rstate": m.READINESS_STATE, "today": today, "today_sub": "Python: shart operatorlari",
            "nx": {"label": label, "title": title, "sub": sub, "pct": pct, "text": text, "url": url, "min": mins,
                   "alert": state == "nazorat"},
            "onboarding": steps, "new_user": bool(request.args.get("yangi")),
            "done_steps": request.args.get("qadam", 0, type=int) or 0}


@bp.get("/diagnostika")
def diagnostic():
    """Diagnostika taklifi. Yangi o'qituvchi shu yerdan boshlaydi: diagnostika yoki umumiy reja (roles.START_OPEN)."""
    from flask_login import current_user

    from ..services import catalog
    topics, minutes = catalog.diagnostic_estimate()
    return render_template("user/diagnostic.html", topics=topics, minutes=minutes, first=current_user.starting,
                           pending=_diag_pending())


def _diag_pending():
    """Diagnostika tanlangan, lekin hali yakunlanmagan: (boshlanganmi, urinish manzili)."""
    from flask_login import current_user

    from ..services import attempts as at
    from ..services import test_builder as tb
    if current_user.start_mode != "diag" or at.finished(current_user.id, "diagnostic", limit=1):
        return None
    from .test import attempt_url
    a = next((x for x in tb.unfinished(current_user.id) if x.kind == "diagnostic"), None)
    return {"started": a is not None, "url": attempt_url(a) if a else url_for("test.question", turi="diagnostika")}


@bp.post("/boshlash")
def start():
    """Diagnostika (reja natijadan tuziladi) yoki umumiy reja. Diagnostikadan voz kechilsa, boshlangani bekor qilinadi."""
    from flask import redirect
    from flask_login import current_user

    from ..extensions import db
    from ..services import attempts as at
    from ..services import test_builder as tb
    choice = field("choice")
    if choice not in ("diag", "plain"):
        return respond(errors={"choice": _("Tanlang")}, template="user/diagnostic.html", topics=0, minutes=0, first=True, pending=None)
    if current_user.start_mode != "tested":                     # diagnostika natijasi bor bo'lsa, reja undan tuzilaveradi
        current_user.start_mode = choice
    if choice == "plain":
        for a in tb.unfinished(current_user.id):
            if a.kind == "diagnostic":
                at.cancel(a)
    db.session.commit()
    to = url_for("test.question", turi="diagnostika") if choice == "diag" else url_for("user.home")
    if choice == "plain":
        return respond(redirect_to=to, message=_("Umumiy o‘quv reja bo‘yicha boshlaysiz. Diagnostikani keyinroq ham topshirish mumkin"))
    return redirect(to) if not request.accept_mimetypes.best == "application/json" else respond(redirect_to=to)


@bp.get("/diagnostika/natija")
def diagnostic_result():
    """Oxirgi diagnostika natijasi (bazadan). Topshirilmagan bo'lsa — ishlab chiqishda namuna, aks holda taklif sahifasi."""
    from flask import redirect
    from flask_login import current_user

    from ..services import attempts as at
    from ..services import catalog
    from .test import is_dev, review_of, sample_review
    last = at.finished(current_user.id, "diagnostic", limit=1)
    if last:
        sections = catalog.attempt_by_section(last[0])
        levels = catalog.diagnostic_topics(last[0])
        known = sum(1 for t in levels if t["solid"])
        return render_template("user/diagnostic_result.html", pct=int(last[0].score_pct), sections=sections, topics=len(levels),
                               known=known, levels=levels, removed=sum(t["skipped"] for t in levels),
                               questions=review_of(last[0]), advice=at.advice(last[0]))
    if not is_dev():
        return redirect(url_for("user.diagnostic"))
    return render_template("user/diagnostic_result.html", pct=64, sections=m.SECTIONS, topics=42, known=18,
                           questions=sample_review())


@bp.get("/bilim")
def knowledge():
    """«Bilim darajasi» bo'limi olib tashlandi: holat va foizlar endi «O'quv reja»da. Eski havolalar uchun yo'naltirish."""
    from flask import redirect
    return redirect(url_for("user.plan"), 301)


@bp.get("/bilim/<int:topic_id>")
def topic(topic_id):
    """«Mavzu natijasi» sahifasi olib tashlandi (20.12): holat va foizlar «O'quv reja»da, darslar — mavzuning darslar
    ro'yxatida. Eski havolalar (qidiruv, test natijasi, xatolar) shu ro'yxatga yo'naltiriladi."""
    from flask import redirect
    return redirect(url_for("user.lesson_topic", topic_id=topic_id), 301)


def _came_from(page: str) -> None:
    """Dars sahifasidan ortga qayerga qaytish (22.12): oxirgi ochilgan ro'yxat — "reja" (o'quv reja, bosh sahifa) yoki "mavzu"."""
    from flask import session
    if session.get("lesson_back") != page:
        session["lesson_back"] = page


def _lesson_back(topic_id: int, sid: int) -> tuple[str, str]:
    """(manzil, tugma yozuvi) — foydalanuvchi darsga kirgan ro'yxat; noma'lum bo'lsa — mavzu darslari."""
    from flask import session
    if session.get("lesson_back") == "reja":
        return url_for("user.plan", _anchor=f"m{topic_id}"), _("O‘quv reja")
    return url_for("user.lesson_topic", topic_id=topic_id, _anchor=f"k{sid}"), _("Darslar")


def _lesson_states(user_id: int, topic_id: int):
    """(darslar, {dars: done | wait | current | locked}, boshlangan darslar): birinchi o'tilmagan dars — joriy, undan
    keyingilari yopiq; wait — testi hali tayyor emas. Mavzu sahifasi ham, darsga kirish ham shu qoidadan foydalanadi."""
    from sqlalchemy import func, select

    from ..extensions import db
    from ..models import Subtopic, UserTopicProgress
    from ..services import catalog
    from ..services import lesson_flow as lf
    from ..services.progress import redo, skipped
    subs = db.session.scalars(select(Subtopic).where(Subtopic.topic_id == topic_id, func.coalesce(Subtopic.code, "").not_like("%.K"))
                              .order_by(Subtopic.position, Subtopic.id)).all()
    prow = db.session.get(UserTopicProgress, (user_id, topic_id))
    scores = catalog.lesson_scores(user_id, topic_id)
    started = lf.progress(user_id, [x.id for x in subs])
    done_ids = (skipped(prow) | {sid for sid, pct in scores.items() if pct is not None and pct >= m.PASS_MIN}
                | {sid for sid, st in started.items() if st["done"]}) - redo(prow)
    ready = lf.with_flow([x.id for x in subs])
    states, cur = {}, None
    for x in subs:
        if x.id in done_ids:
            states[x.id] = "done"
        elif x.id not in ready:
            states[x.id] = "wait"
        else:
            states[x.id] = "locked" if cur else "current"
            cur = cur or x.id
    return subs, states, set(started)


@bp.route("/oqim/<int:sid>", methods=["GET", "POST"])
def lesson_flow(sid):
    """Dars oqimi (services/lesson_flow.py, 20.12): test → xato bo'lsa dars videosi → yangi test, to'g'ri javobgacha.
    POST — javob, «Video darsni ko'rish» yoki «Yangi test», keyin shu sahifaga qaytadi."""
    from flask import abort, jsonify, redirect
    from flask_login import current_user

    from ..extensions import db
    from ..models import Subtopic, Topic
    from ..services import lesson_flow as lf
    sub = db.session.get(Subtopic, sid)
    topic = db.session.get(Topic, sub.topic_id) if sub else None
    if sub is None or not topic.is_published:
        abort(404)
    states, started = _lesson_states(current_user.id, topic.id)[1:]
    if states.get(sid) == "locked" and sid not in started:    # 22.12: yopiq dars manzil orqali ham ochilmaydi
        from flask import flash
        flash(_("Bu dars hali yopiq: oldingi dars o‘tilgach ochiladi"))
        return redirect(url_for("user.lesson_topic", topic_id=topic.id, _anchor=f"k{sid}"))
    if request.method == "POST":
        if request.form.get("action") == "oqildi":         # 22.12: material o'qildi (lesson-read.js — JSON, JS'siz — sahifa)
            res = lf.mark_read(current_user.id, sub, request.form.get("part", type=int))
            if request.accept_mimetypes.best == "application/json":
                return jsonify(ok=True, **res)
            return redirect(url_for("user.lesson_flow", sid=sid, _anchor="test" if res["next"] is None else f"p{res['next']}"))
        lf.act(current_user.id, sid, request.form)
        if request.form.get("action") == "chiqish":        # «Testdan chiqish»: vaqt to'xtadi, test «Testlar»da kutadi
            from flask import flash
            flash(_("Test to‘xtatildi. Uni «Testlar» bo‘limidan yoki dars sahifasidan davom ettirishingiz mumkin"))
            return redirect(_lesson_back(topic.id, sid)[0])
        return redirect(url_for("user.lesson_flow", sid=sid))
    return render_template("user/lesson_flow.html", v=lf.screen(current_user.id, sid, request.host_url), sub=sub, topic=topic,
                           back=_lesson_back(topic.id, sid), resources=lf.resources(sid))


@bp.get("/oqim/<int:sid>/material")
def lesson_material(sid):
    """«Darsga o'tish» (22.12): xato savoldan darsning o'ziga — materialiga, testi yoki test natijasiga emas. O'tilgan dars —
    «Qayta o'qish»; testi boshlangan yoki yiqilgan dars — hamma material faqat ko'rish uchun (test holati va o'qish belgilari
    o'zgarmaydi); hali o'qilayotgan yoki yopiq dars — dars oqimi sahifasining o'zi."""
    from flask import abort, redirect
    from flask_login import current_user

    from ..extensions import db
    from ..models import LessonState, Subtopic, Topic
    from ..services import lesson_flow as lf
    from ..services import lesson_review as lr
    sub = db.session.get(Subtopic, sid)
    topic = db.session.get(Topic, sub.topic_id) if sub else None
    if sub is None or not topic.is_published:
        abort(404)
    if _lesson_states(current_user.id, topic.id)[1].get(sid) == "done":
        return redirect(url_for("user.lesson_review", sid=sid))
    st = db.session.get(LessonState, (current_user.id, sid))
    if st is None or (st.stage == lf.MATERIAL and not st.done):
        return redirect(url_for("user.lesson_flow", sid=sid))
    v = {**lr.material(current_user.id, sub, request.host_url), "peek": True}
    return render_template("user/lesson_flow.html", v=v, sub=sub, topic=topic, back=_lesson_back(topic.id, sid),
                           resources=lf.resources(sid))


@bp.route("/oqim/<int:sid>/qayta", methods=["GET", "POST"])
def lesson_review(sid):
    """«Qayta o'qish» (22.12): o'zlashtirilgan darsning materiallari va testi — hech narsa saqlanmaydi (services/lesson_review.py).
    POST: action = test (yangi test) yoki javob; test holati sahifadagi imzolangan tokenda, shuning uchun javobdan keyin yo'naltirilmaydi."""
    from flask import abort, flash, redirect
    from flask_login import current_user

    from ..extensions import db
    from ..models import Subtopic, Topic
    from ..services import lesson_flow as lf
    from ..services import lesson_review as lr
    sub = db.session.get(Subtopic, sid)
    topic = db.session.get(Topic, sub.topic_id) if sub else None
    if sub is None or not topic.is_published:
        abort(404)
    if _lesson_states(current_user.id, topic.id)[1].get(sid) != "done":
        flash(_("«Qayta o‘qish» dars o‘zlashtirilgach ochiladi"))
        return redirect(url_for("user.lesson_topic", topic_id=topic.id, _anchor=f"k{sid}"))
    if request.method == "POST":
        if request.form.get("action") == "javob":
            st = lr.load(request.form.get("token"), current_user.id, sid)
            if st is None:
                flash(_("Test eskirgan — qaytadan boshlang"))
                return redirect(url_for("user.lesson_review", sid=sid))
            v = lr.screen(lr.answer(st, request.form))
        else:
            v = lr.screen(lr.start(current_user.id, sid))
    else:
        v = lr.material(current_user.id, sub, request.host_url)
    return render_template("user/lesson_flow.html", v=v, sub=sub, topic=topic, back=_lesson_back(topic.id, sid),
                           resources=lf.resources(sid) if v["stage"] == "material" else [])


@bp.get("/dars/<int:topic_id>")
def lesson_topic(topic_id):
    """Mavzu (20.12): darslar ro'yxati — o'tilgan, joriy (test → video → yangi test) va yopiq; ekspert qo'shgan qo'shimcha
    manbalar; hamma dars o'tilgach — mavzu testi. Joriy darsdan keyingilari u o'tilmaguncha yopiq."""
    from flask import abort
    from flask_login import current_user

    from ..extensions import db
    from ..models import Section, Topic, UserTopicProgress
    from ..services import catalog
    from ..services import lesson_flow as lf
    from ..services.progress import skipped
    topic = db.session.get(Topic, topic_id)
    if topic is None or not topic.is_published:
        abort(404)
    subs, states, started = _lesson_states(current_user.id, topic_id)
    if not subs:
        abort(404)
    scores = catalog.lesson_scores(current_user.id, topic_id)
    known, flow_pct = skipped(db.session.get(UserTopicProgress, (current_user.id, topic_id))), lf.passed_pcts(current_user.id)
    lessons = []
    for x in subs:
        state = states[x.id]
        # o'zlashtirish foizi (20.12): dars oqimi testidan; diagnostikada to'g'ri javob — 100%; eski dars testi — eng yaxshisi
        pct = flow_pct.get(x.id, scores.get(x.id, 100 if x.id in known else None)) if state == "done" else None
        lessons.append({"id": x.id, "code": x.code, "title": x.title, "state": state, "video": bool(x.video_url),
                        "started": x.id in started, "pct": pct})
    section = db.session.get(Section, topic.section_id)
    _came_from("mavzu")
    return render_template("user/lesson_topic.html", topic=topic, section=section, lessons=lessons,
                           all_done="current" not in states.values() and "done" in states.values())


@bp.get("/reja")
def plan():
    if _sample("oylik"):
        return render_template("user/plan.html", **_sample_plan())
    pending = _diag_pending()
    if pending:                                                   # reja diagnostika natijasidan tuziladi
        return render_template("user/plan.html", plan=[], s=None, excluded=[], diag=pending, test_types=m.TEST_TYPES,
                               mandatory=m.MANDATORY_TYPES, decide=m.lesson_decision, pass_min=m.PASS_MIN, solid_min=m.SOLID_MIN)
    p = _my_plan()
    _came_from("reja")
    return render_template("user/plan.html", plan=p.items, s=p.summary, excluded=p.excluded, test_types=m.TEST_TYPES,
                           mandatory=m.MANDATORY_TYPES, decide=m.lesson_decision, pass_min=m.PASS_MIN, solid_min=m.SOLID_MIN)


def _sample_plan():
    """/ekranlar uchun namunaviy reja (mock.LEARN_PLAN), xuddi servis shaklida."""
    import copy
    items = copy.deepcopy(m.LEARN_PLAN)
    if request.args.get("oylik"):
        cur = next(i for i, x in enumerate(items) if x.get("state") == "current")
        items.insert(cur + 1, dict(m.MONTHLY_DUE))
    from .test import SLUG_OF
    for t in items:
        if t["kind"] == "test":
            t["url"] = url_for("user.control", namuna=1) if t["type"] == "interim" else url_for("test.question", turi=SLUG_OF[t["type"]])
            continue
        t["url"] = url_for("user.lesson", holat="qayta")
        t["test_url"] = url_for("test.question", turi="mavzu")
        t["passed"] = sum(1 for x in t["lessons"] if x["pct"] is not None)
        for x in t["lessons"]:
            x.update(url=url_for("user.lesson"), test_url=url_for("test.question", turi="dars"), testable=True, has_blocks=True)
    return {"plan": items, "s": m.PLAN_SUMMARY, "excluded": [{"name": n, "pct": p} for n, p in m.PLAN_EXCLUDED],
            "test_types": m.TEST_TYPES, "mandatory": m.MANDATORY_TYPES, "decide": m.lesson_decision,
            "pass_min": m.PASS_MIN, "solid_min": m.SOLID_MIN}


def open_lessons(pcts, pass_pct=m.PASS_MIN):
    """Nechta dars ko'rinadi: dars testi muvaffaqiyatli (≥ 70%) topshirilganlari va undan keyingi bitta (joriy) dars.
    Joriy dars testi topshirilmaguncha keyingi darslar ko'rsatilmaydi."""
    n = 0
    for p in pcts:
        n += 1
        if p is None or p < pass_pct:
            break
    return n


@bp.get("/dars")
def lesson():
    """Namunaviy dars (/ekranlar). Ishga tushirilganda — joriy mavzu darsiga yo'naltiradi."""
    from .test import is_dev
    if not is_dev():
        from flask import redirect
        p = _my_plan()
        return redirect(p.current["url"] if p.current else url_for("user.plan"))
    retry = request.args.get("holat") == "qayta"
    topic = next(t for t in m.LEARN_PLAN if t.get("state") == "current")
    # Qayta o'zlashtirish namunasi — barcha dars testlari topshirilgan mavzu
    pcts = [100, 86, 92, 100] if retry else [l["pct"] for l in topic["lessons"]]
    return render_template("user/lesson.html", retry=retry, audio=bool(request.args.get("audio")),
                           pcts=pcts, open_n=open_lessons(pcts),
                           all_passed=all(p is not None and p >= m.PASS_MIN for p in pcts))


@bp.post("/bildirishnomalar/oqildi")
def notifications_seen():
    from flask import jsonify
    from flask_login import current_user

    from ..services import notify
    notify.mark_seen(current_user)
    return jsonify(ok=True)


@bp.get("/tutor/yechim/<ref>")
def tutor_solution(ref):
    """«Yechimini ko'rish»: savol va yechimi AI tutor suhbatiga (JSON). ref — "<urinish uuid>:<tartib>"
    yoki dars testi natijasidan "dars.<imzo>"."""
    import uuid as uuidlib

    from flask import abort, jsonify
    from flask_login import current_user

    from ..services import solutions
    from . import test as vt
    found = None
    head, _sep, pos = ref.rpartition(":")
    if vt.is_dev() and head in ("natija", "sinov"):                  # /ekranlar namunalari
        r = vt.sample_solution(head, int(pos) if pos.isdigit() else -1)
        found = (r, None) if r else None
    elif ref.startswith(solutions.LESSON):
        found = solutions.for_lesson(current_user.id, ref)
    else:
        try:
            found = solutions.for_attempt(current_user.id, uuidlib.UUID(head), int(pos))
        except ValueError:
            pass
    if found is None:
        abort(404, _("Savol topilmadi"))
    r, lesson = found
    url = url_for("user.lesson_topic", topic_id=lesson[0], _anchor=f"k{lesson[1]}") if lesson else None
    return jsonify(ok=True, ask=render_template("partials/solution_ask.html", r=r),
                   html=render_template("partials/solution.html", r=r, lesson_url=url),
                   deep=solutions.prompt(r), short=r["q"].strip()[:90], auto=not r.get("steps"),
                   key=r.get("key") or ref)


@bp.post("/tutor/savol")
def tutor_ask():
    """AI tutor savoli: {q, tarix?, llm?} → {ok, answer} (savollar bankidan tayyor javob), {ok, stream} (brauzer EventSource
    ochadi: AI xizmati avval darslikdan, topmasa LLM) yoki {ok: false, error}. RAG-first (20.12): suhbat boshidagi savol
    avval bankdan qidiriladi; suhbat davomi va «AI bilan batafsil» (llm: true) — to'g'ridan-to'g'ri AI xizmatiga."""
    from flask import jsonify
    from flask_login import current_user

    from ..services import ai_tutor, limits
    body = request.get_json(silent=True) or {}
    q = body.get("q")
    if not isinstance(q, str) or not q.strip() or len(q) > ai_tutor.MAX_QUESTION:
        return jsonify(ok=False, error=_("Savol bo‘sh yoki juda uzun")), 400
    llm = body.get("llm") is True
    if not llm and not ai_tutor._history(body.get("tarix")):
        found = ai_tutor.bank_answer(q)
        if found is not None:                        # bazadan: model chaqirilmaydi, limitlar kamaymaydi
            return jsonify(ok=True, answer=found)
    r = limits.take(("tutor", current_user.id))
    if r.blocked:
        return jsonify(ok=False, error=_("Bir soatda juda ko‘p so‘raldi. %(t)s keyin urinib ko‘ring",
                                         t=limits.wait_text(r.wait))), 429
    try:
        stream = ai_tutor.start_answer(q, body.get("tarix"), _current_topic_name(), current_user.id, llm=llm)
    except ai_tutor.Unavailable as e:
        limits.refund(("tutor", current_user.id))
        msg = {"off": _("AI tutor hozir ulanmagan"), "busy": _("AI tutor hozir band, birozdan keyin urinib ko‘ring")}
        return jsonify(ok=False, error=msg.get(e.reason, _("AI tutor javob bera olmadi"))), 503
    return jsonify(ok=True, stream=stream)


@bp.get("/tutor/oqim/<token>")
def tutor_stream(token):
    """Ishlab chiqishda AI xizmatining SSE oqimini uzatadi; serverda bu yo'lni nginx o'zi xizmatga beradi."""
    from flask import Response, abort

    from ..services import ai_tutor
    lines, status = ai_tutor.stream_proxy(token[:100])
    if status != 200:
        abort(403)
    return Response(lines, mimetype="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@bp.get("/muhit")
@bp.get("/attestatsiya-natija")
def removed_pages():
    """«Kod muhiti» va «Attestatsiya natijam» bo'limlari olib tashlandi (20.12): eski havolalar bosh sahifaga.
    Darsdagi «Kod muhiti» bloki (partials/blocks.html, /muhit/ishga) ishlayveradi."""
    from flask import redirect
    return redirect(url_for("user.home"), 301)


@bp.get("/tutor")
def tutor():
    from .test import is_dev
    return render_template("user/tutor.html", topic=request.args.get("mavzu") or _current_topic_name(), sample=_sample())


def _current_topic_name() -> str:
    from flask_login import current_user

    from ..extensions import db
    from ..models import Topic
    from ..services import test_builder as tb
    tid = tb.current_topic(current_user.id)
    return db.session.get(Topic, tid).title if tid else _("Umumiy")


def _tests_ctx(**extra):
    """«Testlar» sahifasi: yakunlanmagan urinishlar va majburiy testlar jadvali (o'quv rejadan)."""
    from flask_login import current_user

    from ..services import attempts as at
    from ..services import test_builder as tb
    from ..services.timefmt import day_month, now
    from .test import attempt_url, is_dev, type_names, weekly_open
    from .test import close_overdue
    close_overdue()
    rows = tb.unfinished(current_user.id)
    names = at.names(rows, type_names())
    unfinished = []
    for a in rows:
        done = sum(1 for i in a.items if (i.answer or {}).get("v") not in (None, "", []))
        unfinished.append({"key": str(a.client_uuid), "type": a.kind, "name": names[a.id], "url": attempt_url(a),
                           "note": _("%(d)s / %(t)s savol · javoblar saqlangan", d=done, t=a.total),
                           "pct": round(100 * done / a.total) if a.total else 0})
    # Yakunlanmagan dars testlari (dars oqimi, 20.12): «Davom ettirish» vaqtni qayta yoqib, o'sha savolni ochadi
    from ..services import lesson_flow as lf
    for t in lf.unfinished(current_user.id):
        note = _("%(d)s / %(t)s savol", d=t["i"], t=t["n"])
        if t["left"] is not None:
            note += " · " + _("qolgan vaqt %(m)s", m=f"{t['left'] // 60}:{t['left'] % 60:02d}")
        if t["paused"]:
            note += " · " + _("to‘xtatilgan")
        unfinished.append({"key": f"oqim-{t['sid']}", "type": "oqim", "name": f"{t['title']} · {t['topic']}",
                           "url": url_for("user.lesson_flow", sid=t["sid"]), "resume": t["paused"], "note": note,
                           "pct": round(100 * t["i"] / t["n"]) if t["n"] else 0})
    # /ekranlar namunasi: yakunlanmagan majburiy (oylik) test
    if is_dev() and request.args.get("oylik"):
        unfinished.insert(0, {**m.UNFINISHED_MONTHLY, "url": url_for("test.question", turi="oylik")})
    from datetime import timedelta

    from ..services import plan as pl
    today = now()
    p = _my_plan()
    schedule = pl.schedule(p)
    for i in schedule:
        i.setdefault("url", url_for("test.question", turi="mavzu", mavzu=i["topic_id"]) if i.get("topic_id") else None)
    sunday = weekly_open()
    return {"unfinished": unfinished, "test_types": m.TEST_TYPES, "info": m.TEST_TYPE_INFO, "sunday": sunday,
            "can_optional": bool(tb._mastered(current_user.id, 1)),
            "next_sunday": day_month(today + timedelta(days=(6 - today.weekday()) % 7 or 7)), "mandatory": tb.MANDATORY,
            "schedule": schedule, "best": at.best(current_user.id),
            "blocker": next((t for t in unfinished if t["type"] in tb.MANDATORY), None), **extra}


@bp.get("/testlar")
def tests():
    """«Testlar»: yakunlanmagan testlarni davom ettirish va Attestatsiya / Haftalik / Ixtiyoriy testni boshlash.
    Haftalik test faqat yakshanba kuni ochiq."""
    return render_template("user/tests.html", **_tests_ctx())


@bp.post("/kunlik-test/rad-etish")
def daily_skip():
    """Bugungi kunlik testni rad etish: ertangi kungacha rejada ko'rinmaydi (Tuzatish 02.12)."""
    from flask_login import current_user

    from ..extensions import db
    from ..services.timefmt import now as tk_now
    current_user.daily_skip_on = tk_now().date()
    db.session.commit()
    return respond(redirect_to=url_for("user.plan"), message=_("Bugungi kunlik test rad etildi. Ertaga yangisi chiqadi"))


@bp.post("/testlar/<uuid:key>/bekor")
def test_cancel(key):
    """Yakunlanmagan IXTIYORIY testni bekor qilish (javoblar o'chiriladi). Majburiy testni bekor qilib bo'lmaydi."""
    from flask_login import current_user

    from ..services import attempts as at
    from ..services import test_builder as tb
    a = at.get(key, lock=True)
    error = None
    if a is None or a.user_id != current_user.id or a.status != "in_progress":
        error = _("Test topilmadi")
    elif a.kind in tb.MANDATORY or a.kind == "diagnostic":
        error = _("Majburiy testni bekor qilib bo‘lmaydi — uni yakunlang")
    if error:
        return respond(errors={"key": error}, template="user/tests.html", **_tests_ctx())
    at.cancel(a)
    return respond(redirect_to=url_for("user.tests"), message=_("Test bekor qilindi"))


@bp.get("/testlarim")
def tests_old():
    from flask import redirect
    return redirect(url_for("user.tests"), 301)


@bp.get("/nazorat")
def control():
    """Oraliq sinov oldidan: navbati kelgan uch mavzu. Navbat kelmagan bo'lsa — «Testlar»ga."""
    from flask import flash, redirect
    if _sample():
        names = ["Shart operatorlari", "Sikllar (for, while)", "Funksiyalar"]
    else:
        it = next((t for t in _my_plan().interims if t["state"] in ("due", "started")), None)
        if it is None:
            flash(_("Oraliq sinov navbati hali kelmagan"))
            return redirect(url_for("user.tests"))
        names = [t["name"] for t in it["topics"]]
    return render_template("user/control.html", names=names)


@bp.get("/ixtiyoriy-test")
def optional():
    from flask_login import current_user

    from ..services import catalog
    return render_template("user/optional.html", topics=catalog.optional_topics(current_user.id), status=m.STATUS)


def _result_row(a, names) -> dict:
    from ..services.timefmt import when
    minutes = max(1, round((a.finished_at - a.started_at).total_seconds() / 60))
    return {"id": a.id, "type": a.kind, "name": names[a.id], "when": when(a.finished_at), "pct": int(a.score_pct),
            "decision": a.decision, "n": a.total, "min": minutes}


@bp.get("/natijalar")
def results():
    from flask_login import current_user

    from ..services import attempts as at
    from ..services.timefmt import TASHKENT
    from .test import is_dev, type_names
    rows = [] if is_dev() and request.args.get("bosh") else at.finished(current_user.id, limit=300)
    names, full = at.names(rows, type_names()), at.full_marks(rows)
    out = []
    for a in rows:                                           # 22.12: jadval ko'rinishi — tur alohida belgida, nomda takrorlanmaydi
        r = _result_row(a, names)
        ball = round(a.correct or 0, 1)
        r.update(title=r["name"].split(": ", 1)[-1], group=at.group_of(a.kind), right=full.get(a.id, 0),
                 ball=int(ball) if ball == int(ball) else ball, date=a.finished_at.astimezone(TASHKENT).strftime("%d.%m.%Y %H:%M"))
        out.append(r)
    return render_template("user/results.html", results=out, stats={"": at.totals(current_user.id), **at.totals_by(current_user.id)},
                           decision=m.DECISION, test_types=m.TEST_TYPES)


@bp.get("/natijalar/<int:rid>")
def result_detail(rid):
    """Yakunlangan test: har bir savol va javob (xato — qizil, to'g'ri javob — yashil) va qayta topshirish."""
    from flask import abort
    from flask_login import current_user

    from ..extensions import db
    from ..models import TestAttempt
    from ..services import attempts as at
    from .test import retry_url, review_of, sample_review, type_names
    a = db.session.get(TestAttempt, rid)
    if a is not None and a.user_id == current_user.id and a.status == "submitted":
        return render_template("user/result_detail.html", r=_result_row(a, at.names([a], type_names())),
                               questions=review_of(a), decision=m.DECISION, test_types=m.TEST_TYPES,
                               staged=at.is_staged(a), retry=retry_url(a), sample=False,
                               advice=at.advice(a) if at.is_staged(a) else None)
    # /ekranlar namunalaridagi (reja, dars) natija havolalari: id ≥ m.MOCK_RID
    from .test import is_dev
    r = next((x for x in m.RESULTS if x["id"] == rid), None)
    if not r or not is_dev():
        abort(404)
    from .test import SLUG_OF
    retry = None if r["pct"] >= m.SOLID_MIN else (
        url_for("test.exam") if r["type"] == "exam" else url_for("test.question", turi=SLUG_OF.get(r["type"], "mavzu")))
    return render_template("user/result_detail.html", r=r, questions=sample_review(), decision=m.DECISION,
                           test_types=m.TEST_TYPES, staged=r["type"] in m.STAGED_TYPES, retry=retry, sample=True)


@bp.get("/xatolar")
def errors():
    from flask_login import current_user

    from ..services import catalog
    items, total = catalog.error_items(current_user.id)
    links = lesson_links(items)                       # savol tegishli darsga (dars oqimi, dars joyi); darsi yo'q — mavzuga
    for e in items:
        e["url"] = links.get(e["sid"]) or url_for("user.lesson_topic", topic_id=e["topic_id"])
    return render_template("user/errors.html", recommended=_recommended(), items=items, total=total)


@bp.get("/eslatmalar")
def notes():
    # Eslatmalar qurilmada (localStorage); namuna faqat /ekranlar uchun
    seed = [{"id": i + 1, "topic": t, "title": "", "text": text, "code": src or "", "when": when}
            for i, (t, text, src, when) in enumerate(m.NOTES)] if _sample() else []
    from ..services import catalog
    topics = list(dict.fromkeys([n["topic"] for n in seed] + [t["name"] for t in catalog.topic_titles()]))
    return render_template("user/notes.html", notes=seed, topics=topics, current_topic=_current_topic_name())


@bp.get("/muhokamalar")
def discussions():
    # Muhokamalar hali bazada emas: haqiqiy foydalanuvchiga bo'sh, namuna faqat /ekranlar uchun
    return render_template("user/discussions.html", items=m.DISCUSSIONS if _sample() else [])


@bp.get("/muhokama")
def discussion():
    if not _sample():
        from flask import redirect
        return redirect(url_for("user.discussions"))
    return render_template("user/discussion.html", msgs=m.DISCUSSION)


def _objections_ctx():
    from flask_login import current_user

    from ..services import objections as ob
    return {"items": ob.mine(current_user.id), "state": m.OBJ_STATE}


def _objection_fields() -> dict:
    errors = validate({
        "reason": (field("reason"), lambda v: None if v in OBJECTION_REASONS else _("Sababni tanlang")),
        "note": (field("note"), lambda v: None if len(v) <= 1000 else _("Izoh 1000 belgidan oshmasin")),
    })
    if not errors and field("reason") == "other" and not field("note"):
        errors = {"note": _("«Boshqa» sababini izohda yozing")}
    return errors


@bp.get("/etirozlarim")
def objections():
    return render_template("user/objections.html", **_objections_ctx())


@bp.post("/etirozlarim/<int:oid>/tahrir")
def objection_edit(oid):
    """Hali ko'rib chiqilmagan e'tirozning sababi va izohini o'zgartirish."""
    from flask_login import current_user

    from ..extensions import db
    from ..services import objections as ob
    o = ob.own(current_user.id, oid)
    if o is None:
        errors = {"reason": _("E’tiroz topilmadi")}
    elif o.status != "review":
        errors = {"reason": _("Ko‘rib chiqilgan e’tirozni o‘zgartirib bo‘lmaydi")}
    else:
        errors = _objection_fields()
    if not errors:
        o.reason, o.text = field("reason"), field("note")
        db.session.commit()
    return respond(errors=errors, template="user/objections.html", **_objections_ctx(),
                   redirect_to=url_for("user.objections"), message=_("E’tiroz yangilandi"))


@bp.post("/etirozlarim/<int:oid>/ochirish")
def objection_delete(oid):
    """Hali ko'rib chiqilmagan e'tirozni o'chirish. Ko'rib chiqilgani (qabul/rad) o'chirilmaydi."""
    from flask_login import current_user

    from ..extensions import db
    from ..services import objections as ob
    o = ob.own(current_user.id, oid)
    errors = None
    if o is None:
        errors = {"id": _("E’tiroz topilmadi")}
    elif o.status != "review":
        errors = {"id": _("Ko‘rib chiqilgan e’tirozni o‘chirib bo‘lmaydi")}
    else:
        db.session.delete(o)
        db.session.commit()
    return respond(errors=errors, template="user/objections.html", **_objections_ctx(),
                   redirect_to=url_for("user.objections"), message=_("E’tiroz o‘chirildi"))


@bp.get("/sertifikatlar")
def certificates():
    from flask_login import current_user
    from sqlalchemy import select

    from ..extensions import db
    from ..models import Certificate
    from ..services import certificates as cs
    mine = [cs.view(c) for c in db.session.scalars(select(Certificate).where(Certificate.user_id == current_user.id)
                                                    .order_by(Certificate.issued_on.desc(), Certificate.id.desc()))]
    sample = _sample() and not mine
    return render_template("user/certificates.html", mine=mine, sample=cs.sample_view(m.CERT_TOPICS) if sample else None)


@bp.get("/sertifikat/<cert_no>")
def certificate_print(cert_no):
    """Bosma ko'rinish (brauzer «PDF'ga saqlash»). Faqat egasiga; ishlab chiqishda namunaviy raqam — namuna."""
    from flask import abort
    from flask_login import current_user

    from ..services import certificates as cs
    from .test import is_dev
    c = cs.find(cert_no)
    if c is not None and c.user_id == current_user.id:
        v = cs.view(c)
    elif c is None and cert_no.upper() == cs.SAMPLE_NO and is_dev():
        v = cs.sample_view(m.CERT_TOPICS)
    else:
        abort(404)
    return render_template("user/certificate_print.html", v=v)


@bp.get("/profil")
def profile():
    return render_template(PROFILE_TPL, **account.context("user", "user"))


@bp.get("/yana")
def more():
    return render_template("user/more.html")


@bp.get("/yordam")
def help():
    return render_template("user/help.html")


# ---------- Formalar (POST). Tekshiruv: app/forms.py ----------


# Profil formalari (ism, telefon/email, parol, maxfiy so'z) — uchala rol uchun umumiy: app/views/account.py
PROFILE_TPL = "user/profile.html"


@bp.post("/profil/malumotlar")
def profile_info():
    return account.save_info("user", "user", PROFILE_TPL)


@bp.post("/profil/parol-tekshirish")
def password_check():
    return account.password_check()


@bp.post("/profil/aloqa/kod")
def contact_code():
    return account.contact_code("user", "user", PROFILE_TPL)


@bp.post("/profil/aloqa/tasdiq")
def contact_confirm():
    return account.contact_confirm("user", "user", PROFILE_TPL)


@bp.post("/profil/maxfiy-soz")
def profile_secret():
    return account.save_secret("user", "user", PROFILE_TPL)


@bp.post("/profil/parol")
def profile_password():
    return account.change_password("user", "user", PROFILE_TPL)


@bp.post("/profil/hudud")
def profile_region():
    region, district = field("region"), field("district")
    errors = validate({"region": (region, lambda v: None if v in REGIONS else _("Viloyatni ro‘yxatdan tanlang")),
                       "district": (district, lambda v: None if check_district(region, v) else _("Tumanni ro‘yxatdan tanlang"))})
    if not errors:
        from flask_login import current_user

        from ..extensions import db
        current_user.region, current_user.district = region, district or None
        db.session.commit()
    return respond(errors=errors, template=PROFILE_TPL, **account.context("user", "user", open="reg"),
                   redirect_to=url_for("user.profile"), message=_("Hudud saqlandi"))


@bp.post("/profil/ochirish")
def account_delete():
    """O'qituvchi akkauntini o'zi butunlay o'chiradi (parol bilan). Sertifikatlar qoladi (user_id NULL)."""
    from flask import make_response, session
    from flask_login import current_user, logout_user

    from ..services import admin_users as au
    errors = validate({
        "pw": (request.form.get("confirm", ""), lambda v: account.check_current_password(v) if current_user.password_hash else None),
        "sure": (field("sure"), lambda v: None if v == "1" else _("Tasdiqlang: barcha ma’lumotlar o‘chiriladi")),
    })
    if errors:
        return respond(errors=errors, template=PROFILE_TPL, **account.context("user", "user", open="delete"))
    user = current_user._get_current_object()
    au.delete_account(user, user.id)
    session.clear()
    logout_user()
    resp = make_response(respond(redirect_to=url_for("auth.guest"), message=_("Akkauntingiz va ma’lumotlaringiz o‘chirildi")))
    resp.headers["Clear-Site-Data"] = '"cache", "storage"'        # qurilmadagi eslatmalar, tutor suhbati
    return resp


@bp.post("/etiroz")
def objection_create():
    """Test davomida yoki natija sahifasida savolga e'tiroz (services/objections.py).
    "namuna:…" — /ekranlar dagi namunaviy savol: tekshiriladi, lekin saqlanmaydi (faqat ishlab chiqishda)."""
    from flask_login import current_user

    from ..services import objections as ob
    from .test import is_dev
    errors = {**validate({"question": (field("question"), required)}), **_objection_fields()}
    if not errors and not (is_dev() and field("question").startswith("namuna:")):
        try:
            ob.create(current_user.id, field("question"), field("reason"), field("note"), field("urgent") == "1")
        except ob.ObjectionError as e:
            errors = {"reason": str(e)}
    return respond(errors=errors, template="user/objections.html", **_objections_ctx(),
                   redirect_to=url_for("user.objections"),
                   message=_("E’tirozingiz qabul qilindi. Ekspert xulosasi «E’tirozlarim» bo‘limida ko‘rinadi"))


@bp.post("/muhokama")
def discussion_reply():
    body = field("body")
    errors = validate({"body": (body, lambda v: _("Xabarni yozing") if len(v) < 2 else
                                (None if len(v) <= 2000 else _("Xabar 2000 belgidan oshmasin")))})
    return respond(errors=errors, template="user/discussion.html", msgs=m.DISCUSSION,
                   redirect_to=url_for("user.discussion"), message=_("Fikringiz qo‘shildi"),
                   data={"author": f"{m.ME['first']} {m.ME['last']}", "when": "Hozir", "body": body})


@bp.post("/eslatmalar")
def notes_save():
    """Eslatmalar hozircha brauzerda saqlanadi; server tekshiradi va backendda shu yerga yozadi."""
    errors = validate({
        "topic": (field("topic"), required),
        "text": (field("text"), lambda v: _("Qaydni yozing") if not v else (None if len(v) <= 5000 else _("Qayd 5000 belgidan oshmasin"))),
        "code": (field("code"), lambda v: None if len(v) <= 5000 else _("Kod 5000 belgidan oshmasin")),
    })
    return respond(errors=errors, template="user/notes.html", notes=[], topics=[], current_topic=_current_topic_name(),
                   redirect_to=url_for("user.notes"), message=_("Eslatma saqlandi"))

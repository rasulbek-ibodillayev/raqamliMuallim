"""raqamliMuallim — Flask ilova fabrikasi.

Ekranlar hozircha namunaviy ma'lumotlar (mock.py) bilan ishlaydi.
Ma'lumotlar bazasi modellari: app/models (TZ 23-bo'lim), migratsiyalar: migrations/.
"""
import os

from flask import Flask

DEFAULT_DB = "postgresql+psycopg://raqamli:raqamli@localhost:5432/raqamli"  # docker-compose.yml dagi db


def _base(config: dict | None) -> Flask:
    """Sozlamalar, baza va til: veb-ilova va fon jarayoni uchun umumiy."""
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", DEFAULT_DB)
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True, "hide_parameters": True}      # xato matniga email, parol xeshi tushmasin
    # /ekranlar va /_rol/<rol> — faqat ishlab chiqishda (debug rejimi yoki RM_DEV_TOOLS=1)
    app.config["DEV_TOOLS"] = os.environ.get("RM_DEV_TOOLS") == "1"
    # Google orqali kirish (services/google_auth.py); bo'sh bo'lsa — ulanmagan
    app.config["GOOGLE_CLIENT_ID"] = os.environ.get("GOOGLE_CLIENT_ID")
    app.config["GOOGLE_CLIENT_SECRET"] = os.environ.get("GOOGLE_CLIENT_SECRET")
    # Telegram bot (services/telegram.py); token bo'lmasa — ulanmagan. PUBLIC_URL — xabardagi havolalar uchun
    app.config["TELEGRAM_BOT_TOKEN"] = os.environ.get("TELEGRAM_BOT_TOKEN")
    app.config["TELEGRAM_BOT_NAME"] = (os.environ.get("TELEGRAM_BOT_NAME") or "raqamliMuallimBot").lstrip("@")
    app.config["PUBLIC_URL"] = os.environ.get("RM_PUBLIC_URL")
    # Email (services/mail.py); SMTP_HOST yoki SMTP_FROM bo'lmasa — ulanmagan
    for k in ("SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASS", "SMTP_FROM"):
        app.config[k] = os.environ.get(k)
    # AI xizmati (ai_service/, services/ai_tutor.py); bo'sh bo'lsa — ulanmagan
    for k in ("AI_SERVICE_URL", "AI_SERVICE_KEY"):
        app.config[k] = os.environ.get(k)
    # AI tutor oqimi: serverda nginx shu yo'lni AI xizmatining /v1/oqim/ iga uzatadi (16-bosqich)
    app.config["AI_STREAM_PREFIX"] = os.environ.get("AI_STREAM_PREFIX") or "/app/tutor/oqim/"
    from . import security
    security.configure(app, config or {})
    app.config.update(config or {})

    from .extensions import db
    from . import i18n, models  # noqa: F401 — Alembic barcha jadvallarni ko'rishi uchun

    db.init_app(app)
    i18n.init_app(app)
    return app


def create_worker_app(config: dict | None = None) -> Flask:
    """Alohida fon jarayoni (worker.py): sahifalar va kirish tizimi yuklanmaydi."""
    return _base(config)


def create_app(config: dict | None = None) -> Flask:
    app = _base(config)
    from . import security
    from .extensions import db, login_manager
    if os.environ.get("FLASK_RUN_FROM_CLI") == "true":      # `flask db …`; server worker'iga kerak emas (12 MB RAM)
        from flask_migrate import Migrate
        Migrate(app, db, compare_type=True)

    login_manager.init_app(app)
    # "basic": telefonda IP tez-tez almashadi, "strong" esa bunda foydalanuvchini chiqarib yuborardi
    login_manager.session_protection = "basic"

    @login_manager.user_loader
    def load_user(user_id):
        from .models.users import User
        return User.by_session(user_id)      # bloklangan yoki paroli almashgan akkaunt ochiq sessiyada ham chiqadi

    from . import cli
    cli.init_app(app)

    security.init_app(app)
    from . import worker
    worker.embed(app)

    # CSRF: barcha POST so'rovlar (formalar — yashirin maydon, fetch — X-CSRFToken sarlavhasi)
    from flask_wtf.csrf import CSRFProtect
    app.extensions["csrf"] = CSRFProtect(app)

    from . import roles
    roles.init_app(app)

    from .views import auth, user, test, expert, admin, meta, api, telegram

    for bp in (meta.bp, auth.bp, user.bp, test.bp, expert.bp, admin.bp, api.bp, telegram.bp):
        app.register_blueprint(bp)
    app.extensions["csrf"].exempt(telegram.webhook)          # Telegram'dan keladi: maxfiy sarlavha bilan tekshiriladi

    from flask import jsonify, render_template, request
    from werkzeug.exceptions import HTTPException

    def wants_json() -> bool:
        return request.path.startswith("/api/") or request.accept_mimetypes.best == "application/json"

    def too_large() -> str:
        from flask_babel import gettext
        from .security import MB
        return gettext("Yuborilgan ma’lumot juda katta (ko‘pi bilan %(n)s)", n=f"{request.max_content_length // MB} MB"
                       if request.max_content_length >= MB else f"{request.max_content_length // 1024} KB")

    @app.errorhandler(HTTPException)
    def http_error(e):
        if wants_json():
            return jsonify(ok=False, error=too_large() if e.code == 413 else e.description), e.code
        code = e.code if e.code in (400, 403, 404, 413) else 500
        return render_template("errors/error.html", code=code), e.code

    @app.errorhandler(Exception)
    def server_error(e):
        app.logger.exception(e)
        if wants_json():
            return jsonify(ok=False, error="Server xatosi"), 500
        return render_template("errors/error.html", code=500), 500

    @app.before_request
    def daily_activity():
        from flask_login import current_user
        if request.endpoint in (None, "static", "meta.service_worker") or not current_user.is_authenticated:
            return
        from .services.activity import touch
        touch(current_user, request.headers.get("User-Agent", ""), request.cookies.get("rm_pwa") == "1")

    from . import mock
    from .services import settings as conf

    from flask import get_template_attribute

    ui_macros = ("icon", "ai_head", "badge", "status_dot", "status_badge", "progress", "pct_color", "ring",
                 "code", "spark", "page_head", "back", "composer", "field_error", "objection_btn", "csrf", "eye", "no_autofill")

    @app.context_processor
    def inject_globals():
        # _ui.html makroslari barcha shablonlarda importsiz ishlaydi
        ui = {name: get_template_attribute("_ui.html", name) for name in ui_macros}
        # errors/form — forma xatolari va kiritilgan qiymatlar (forms.respond beradi), standart: bo'sh
        from .views.account import with_user
        from .views.test import TYPE_SLUGS
        # me / staff_of — kirgan foydalanuvchining ismi va aloqasi, qolgani hozircha mock'dan
        return {"errors": {}, "form": {}, "me": with_user(mock.ME), "test_slug": {v: k for k, v in TYPE_SLUGS.items()}, "nav": mock.NAV, "notifications": _notifications,
                "search_index": _search_index, "staff_of": lambda r: with_user(mock.STAFF.get(r, {})), "learner_meta": _learner_meta, "conf": conf.get, **ui}

    def _notifications():
        """Qo'ng'iroqcha (faqat o'qituvchi sahifalarida chaqiriladi)."""
        from flask_login import current_user
        from .services import notify
        return notify.list_for(current_user) if current_user.is_authenticated and current_user.role == "user" else []

    def _learner_meta():
        """O'qituvchi sahifalari uchun: foydalanuvchi va joriy mavzu id'si (0 — hamma mavzu o'zlashtirilgan)."""
        from flask_login import current_user
        if not current_user.is_authenticated or current_user.role != "user":
            return None
        from .services.test_builder import current_topic
        return {"uid": current_user.id, "topic": current_topic(current_user.id) or 0}

    def _search_index():
        """Tezkor qidiruv (Ctrl+K) uchun sahifalar va mavzular ro'yxati."""
        from flask import url_for
        from flask_babel import gettext as tr
        # Guruh nomlari tanlangan tilda: learner.js ham shu matnni rmT("sections") orqali oladi
        sec, top = tr("Bo‘limlar"), tr("Mavzular")
        items = [{"g": sec, "t": str(label), "u": url_for(e), "i": ic} for e, label, ic, _ in mock.NAV["user"]]
        for _, group in mock.NAV["user_groups"]:
            items += [{"g": sec, "t": str(label), "u": url_for(e), "i": ic} for e, label, ic in group]
        items += [{"g": sec, "t": tr(label), "u": url_for(e), "i": ic} for e, label, ic in [
            ("user.profile", "Profil va sozlamalar", "user"), ("user.optional", "Ixtiyoriy test", "settings"),
            ("user.diagnostic", "Diagnostika", "target")]]
        from .services.catalog import topic_titles
        items += [{"g": top, "t": t["name"], "s": t["section"], "u": url_for("user.lesson_topic", topic_id=t["id"]), "i": "book"}
                  for t in topic_titles()]
        return items

    import base64

    from .services import highlight, media, text_tables
    app.jinja_env.filters["q_text"] = text_tables.html      # savol matni: ichidagi jadval — haqiqiy jadval (23.12)
    app.jinja_env.globals.update(media_html=media.of, drawing=media.drawing, option_html=media.option, option_text=media.option_text, hl=highlight.highlight, hl_lang=highlight.norm_lang)
    from .services.attempts import LEVELS
    from .services.lesson_flow import tip_letter
    app.jinja_env.globals.update(tip_letter=tip_letter, level_name=lambda d: str(LEVELS.get(d, d)))   # 21.12: A, B … va Oson/O'rta/Qiyin

    @app.template_filter("b64")
    def b64(value: str) -> str:
        """Oldindan tayyorlangan SVG sxemani <img src="data:..."> uchun (partials/blocks.html)."""
        return base64.b64encode((value or "").encode()).decode()

    @app.template_filter("svg_width")
    def svg_width(value: str) -> int:
        """Mermaid SVG ning tabiiy kengligi (style="max-width: Npx" yoki viewBox): sxema undan kattalashtirilmaydi —
        tor (vertikal) sxema butun kenglikka cho'zilib, yozuvlari ulkan bo'lib ketmasin. Topilmasa — 0."""
        import re
        head = (value or "")[:1000]
        m = re.search(r"max-width:\s*([\d.]+)px", head) or re.search(r'viewBox="[-\d.]+\s+[-\d.]+\s+([\d.]+)', head)
        return int(float(m.group(1))) if m else 0

    @app.template_filter("rich_text")
    def rich_text(value):
        """Dars matni bloki (20.12): xatboshilar bo'sh qator bilan; «- » bilan boshlangan qatorlar — ro'yxat, «1. » — raqamli
        ro'yxat; **qalin** (yulduzcha ichida chetida bo'sh joy yo'q — Python'dagi ** amali tegilmaydi). Avval ekranlanadi."""
        import re

        from markupsafe import Markup, escape

        def inline(s):
            return re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<b>\1</b>", str(escape(s)))
        out = []
        for p in (value or "").replace("\r", "").split("\n\n"):
            lines = [x.strip() for x in p.split("\n") if x.strip()]
            if not lines:
                continue
            if all(x.startswith("- ") for x in lines):
                out.append("<ul>" + "".join(f"<li>{inline(x[2:])}</li>" for x in lines) + "</ul>")
            elif all(re.match(r"\d+\. ", x) for x in lines):
                out.append("<ol>" + "".join(f"<li>{inline(re.sub(r'^\d+\. ', '', x))}</li>" for x in lines) + "</ol>")
            else:
                head = [x for x in lines if not x.startswith("- ")]
                items = [x for x in lines if x.startswith("- ")]
                if items and lines[:len(head)] == head:     # «Sarlavha:» qatori va undan keyin ro'yxat
                    out.append(f"<p>{inline(' '.join(head))}</p><ul>" + "".join(f"<li>{inline(x[2:])}</li>" for x in items) + "</ul>")
                else:
                    out.append(f"<p>{inline(' '.join(lines))}</p>")
        return Markup("".join(out))

    @app.template_filter("md_inline")
    def md_inline(value):
        """AI matnidagi **qalin** va `kod` (partials/ai_blocks.html): avval ekranlanadi, keyin faqat shu ikki belgi."""
        import re

        from markupsafe import Markup, escape
        text = str(escape(value or ""))
        text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
        return Markup(re.sub(r"`([^`]+)`", r"<code>\1</code>", text))

    return app

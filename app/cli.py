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

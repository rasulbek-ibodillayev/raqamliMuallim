"""Foydalanuvchilar."""
from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, CheckConstraint, Date, DateTime, ForeignKey, Index, String, text, true
from sqlalchemy.orm import Mapped, mapped_column
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db
from ._base import JSONB, PK, Timestamps, one_of, pk

ROLES = ("user", "expert", "admin")
# O'qituvchi qanday boshladi: NULL — hali tanlamagan, diag — diagnostika qabul qilingan (yakunlanmagan), tested — diagnostika
# yakunlangan, plain — rad etgan (umumiy reja). NULL va diag paytida faqat bosh sahifa va profil ochiq (roles.py)
START_MODES = ("diag", "tested", "plain")


def _hash(value: str) -> str:
    """Werkzeug xeshi (standart: scrypt). Testlarda PASSWORD_HASH_METHOD bilan tezroq usul beriladi."""
    from flask import current_app
    method = current_app.config.get("PASSWORD_HASH_METHOD", "scrypt")
    return generate_password_hash(value, method=method)


_DUMMY: str | None = None


class User(Timestamps, db.Model):
    __tablename__ = "users"
    __table_args__ = (
        one_of("role", ROLES),
        one_of("start_mode", START_MODES),
        Index("uq_users_google_sub", "google_sub", unique=True, postgresql_where=text("google_sub IS NOT NULL")),
        Index("ix_users_warned_at", "warned_at", postgresql_where=text("warned_at IS NOT NULL")),
        # Kamida bitta kirish usuli bo'lishi shart
        CheckConstraint("phone IS NOT NULL OR email IS NOT NULL OR telegram_id IS NOT NULL", name="has_login"),
    )

    id: Mapped[int] = pk()
    phone: Mapped[str | None] = mapped_column(String(20), unique=True)          # +998901234567
    email: Mapped[str | None] = mapped_column(String(254), unique=True)         # kichik harflarda saqlanadi
    password_hash: Mapped[str | None] = mapped_column(String(255))             # Telegram yoki Google orqali kirganda bo'sh
    secret_hash: Mapped[str | None] = mapped_column(String(255))               # maxfiy so'z (parolni tiklash uchun)
    telegram_id: Mapped[int | None] = mapped_column(BigInteger, unique=True)
    google_sub: Mapped[str | None] = mapped_column(String(64))                 # Google akkaunti id'si (email o'zgarsa ham shu)
    first_name: Mapped[str] = mapped_column(String(80))
    last_name: Mapped[str] = mapped_column(String(80))
    role: Mapped[str] = mapped_column(String(10), default="user", server_default="user")
    region: Mapped[str | None] = mapped_column(String(80))
    district: Mapped[str | None] = mapped_column(String(80))
    consent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # maxfiylik siyosatiga rozilik
    exam_date: Mapped[date | None] = mapped_column(Date)                          # attestatsiya sanasi (admin kiritadi)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    start_mode: Mapped[str | None] = mapped_column(String(6))                    # START_MODES
    notif_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # bildirishnomalar shu vaqtgacha o'qilgan
    warned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))      # 6 oylik o'chirish ogohlantirishi (services/inactive.py)
    daily_skip_on: Mapped[date | None] = mapped_column(Date)                       # shu kuni kunlik test rad etilgan (plan.py)

    # Flask-Login: sessiyada "<id>.<belgi>" saqlanadi; is_active=False bo'lsa kira olmaydi
    def get_id(self) -> str:
        return f"{self.id}.{self.auth_tag()}"

    def auth_tag(self) -> str:
        """Parolga bog'langan qisqa imzo: parol almashsa boshqa qurilmalardagi sessiya va «eslab qolish» cookie'lari
        o'z-o'zidan bekor bo'ladi (bazada sessiyalar jadvali kerak emas)."""
        import hashlib
        import hmac

        from flask import current_app
        raw = hmac.new(current_app.config["SECRET_KEY"].encode(), f"session|{self.id}|{self.password_hash or ''}".encode(), hashlib.sha256)
        return raw.hexdigest()[:20]

    @classmethod
    def by_session(cls, value: str) -> "User | None":
        import hmac
        uid, _sep, tag = value.partition(".")
        user = db.session.get(cls, int(uid)) if uid.isascii() and uid.isdigit() and len(uid) < 19 else None
        return user if user is not None and user.is_active and hmac.compare_digest(tag.encode(), user.auth_tag().encode()) else None

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False

    def set_password(self, pw: str) -> None:
        self.password_hash = _hash(pw)

    def check_password(self, pw: str) -> bool:
        return bool(self.password_hash) and check_password_hash(self.password_hash, pw)

    @staticmethod
    def spend_hash_time(value: str) -> None:
        """Akkaunt topilmaganda ham xesh hisoblanadi: javob vaqtidan kimning ro'yxatdan o'tgani bilinmasin."""
        global _DUMMY
        if _DUMMY is None:
            _DUMMY = _hash("-")
        check_password_hash(_DUMMY, value)

    def set_secret(self, secret: str) -> None:
        """Maxfiy so'z normallashtirilgan holda (forms.norm_secret) xeshlanadi."""
        from ..forms import norm_secret
        self.secret_hash = _hash(norm_secret(secret))

    def check_secret(self, secret: str) -> bool:
        from ..forms import norm_secret
        return bool(self.secret_hash) and check_password_hash(self.secret_hash, norm_secret(secret))

    @classmethod
    def by_login(cls, login: str) -> "User | None":
        """Telefon (+998...) yoki email bo'yicha topadi."""
        from ..forms import norm_phone
        v = (login or "").strip()
        if not v:
            return None
        q = cls.email == v.lower() if "@" in v else cls.phone == norm_phone(v)
        return db.session.scalar(db.select(cls).where(q))

    @property
    def starting(self) -> bool:
        """Diagnostika bo'yicha qaror qilinmagan yoki qabul qilingan diagnostika hali yakunlanmagan."""
        return self.role == "user" and self.start_mode in (None, "diag")

    @property
    def remember_for(self):
        """«Eslab qolish» muddati: o'qituvchi telefonida bir yil, ekspert va adminda 7 kun (huquqi keng)."""
        from datetime import timedelta
        return timedelta(days=365 if self.role == "user" else 7)

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def __repr__(self) -> str:
        return f"<User {self.id} {self.role}>"


class ExpertProfile(db.Model):
    """Ekspert huquqlari. Qator yo'q — hamma huquq; areas bo'sh — hamma mavzu (services/experts.py)."""
    __tablename__ = "expert_profiles"

    user_id: Mapped[int] = mapped_column(PK, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    perms: Mapped[list] = mapped_column(JSONB, default=list, server_default="[]")
    areas: Mapped[list] = mapped_column(JSONB, default=list, server_default="[]")      # sections.id

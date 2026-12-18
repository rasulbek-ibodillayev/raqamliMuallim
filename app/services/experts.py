"""Ekspert huquqlari (expert_profiles): nima qila oladi (perms). Huquqlarni admin belgilaydi (8-bosqich).

Qator bo'lmasa — hamma huquq. Ekspert barcha mavzular bo'yicha ishlaydi (Tuzatish 01.12.1): mavzu bo'yicha cheklov
olib tashlandi, expert_profiles.areas va expert_invites.areas ustunlari endi o'qilmaydi (eski qiymatlar e'tiborsiz).
areas()/my_areas()/require_section() chaqiruvlari joyida qoldi — har doim «hammasi».
"""
from flask import abort
from flask_login import current_user
from sqlalchemy import select

from ..extensions import db
from ..models import ExpertProfile, Question, Subtopic, Topic, User

PERMS = ("questions", "review", "topics", "objections")


def perms(user: User) -> set[str]:
    p = db.session.get(ExpertProfile, user.id)
    return set(PERMS) if p is None else set(p.perms) & set(PERMS)


def areas(user: User) -> set[int] | None:
    """Ruxsat etilgan mavzular: None — hammasi (ekspert barcha mavzular bo'yicha ishlaydi)."""
    return None


def my_areas() -> set[int] | None:
    return areas(current_user)


def section_of_question(question_id: int) -> int | None:
    return db.session.scalar(select(Topic.section_id).join(Subtopic, Subtopic.topic_id == Topic.id)
                             .join(Question, Question.subtopic_id == Subtopic.id).where(Question.id == question_id))


def section_of_subtopic(subtopic_id: int) -> int | None:
    return db.session.scalar(select(Topic.section_id).join(Subtopic, Subtopic.topic_id == Topic.id).where(Subtopic.id == subtopic_id))


def require_section(section_id: int | None) -> None:
    """Boshqa mavzu — 403."""
    allowed = my_areas()
    if allowed is not None and section_id not in allowed:
        abort(403)


def save(user_id: int, perm_list) -> None:
    """Commit qilmaydi."""
    db.session.merge(ExpertProfile(user_id=user_id, perms=[p for p in PERMS if p in perm_list], areas=[]))

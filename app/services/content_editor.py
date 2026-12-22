"""«Mavzular va darslar» muharriri (ekspert): bo'lim (sections) → mavzu (topics) → dars (subtopics) → bloklar.

- Dars butunlay saqlanadi (kichik mavzular, bloklar, shablonlar bitta so'rovda). Boshqa ekspert orada saqlagan bo'lsa (rev
  mos emas) — hech narsa yozilmaydi: birovning ishi jimgina bosilib ketmaydi.
- Blok o'zgarsa versiyasi va mazmun xeshi (audio va AI kesh kaliti) yangilanadi, o'zgarmasa tegilmaydi.
- O'chirish: savoli bor kichik mavzu, dars va mavzu o'chmaydi (savollar va natijalar unga bog'langan) — dars nashrdan
  olinadi. Yangi dars nashr qilinmagan holda yaratiladi.
- Muharrir bilmaydigan turdagi bloklar (example) o'zgarmay qoladi.
- Interaktiv mashq (quiz, «dars reja.docx» 2026-12-05): darsning o'zida, ikkala rejimda. Turlari (data.type):
  choice — variantli (izohlar, «Bilmayman», javobi keyin ochiladigan bashorat), fill — bo'sh joy [[javob|muqobil]]
  (variantlardan tanlash yoki yozish), order — qatorlarni tartiblash (Parsons), self — o'z javobini namunaviy bilan
  solishtirish, task — mustaqil masala (daraja, maslahatlar, tipik xato sabablari, yechim). Javob qurilmada tekshiriladi,
  saqlanmaydi, testlar bankiga kirmaydi.
- «O'qituvchi rejimi» ssenariysi (data.say): blok bo'laklariga (gap, kod qatori, jadval qatori, chizma bosqichi) ekspert
  yozgan izohlar ro'yxati; bo'laklash qoidasi static/js/tm-script.js da. Bo'sh qator — avtomatik matn.
"""
import hashlib
import re
from datetime import datetime

from flask_babel import gettext as _
from sqlalchemy import func, select

from ..extensions import db
from ..models import AuditLog, ContentBlock, Course, Question, Section, Subtopic, Topic
from ..models.content import BLOCK_KINDS
from .content_import import _hash
from .question_templates import TEMPLATES

NAME_MAX, TEXT_MAX, CODE_MAX, BLOCKS_MAX, SUBS_MAX = 120, 20_000, 10_000, 60, 40
SAY_MAX, SAY_ITEMS = 600, 200                       # ssenariy: bitta izoh uzunligi va bo'laklar soni
EDITABLE = ("text", "code", "image", "table", "mermaid", "formula", "video", "callout", "links", "quiz", "sandbox")
SANDBOX_LANGS = ("js", "python", "sql", "html")
TM_KINDS = ("text", "callout", "code", "table", "mermaid", "image", "formula")      # ssenariy yoziladigan bloklar
QUIZ_Q, QUIZ_OPT, QUIZ_MIN, QUIZ_MAX = 1000, 300, 2, 6    # mashq: savol va variant uzunligi, variantlar soni
QUIZ_TYPES = ("choice", "fill", "order", "self", "task")
QUIZ_TEXT, QUIZ_BLANKS, QUIZ_LINES = 3000, 12, 12
_BLANK = re.compile(r"\[\[([^\[\]\n]{1,200})\]\]")
_IMG = re.compile(r"(uploads|img)/[\w./-]+\.(png|jpg|jpeg|webp|svg)")


class EditError(ValueError):
    """Foydalanuvchiga ko'rsatiladigan xato."""


class Conflict(EditError):
    pass


def _audit(actor_id: int, action: str, entity: str, entity_id, data: dict | None = None):
    db.session.add(AuditLog(actor_id=actor_id, action=action, entity=entity, entity_id=str(entity_id), data=data or {}))


def _name(value) -> str:
    name = " ".join(str(value or "").split())
    if not name:
        raise EditError(_("Nomini kiriting"))
    if len(name) > NAME_MAX:
        raise EditError(_("Nom %(n)s belgidan oshmasin", n=NAME_MAX))
    return name


# ---------------- Daraxt ----------------

def tree(areas: set[int] | None = None) -> list[dict]:
    """[{"id", "name", "lessons": [{"id", "name", "published", "subs", "blocks", "questions"}]}]"""
    questions = dict(db.session.execute(
        select(Subtopic.topic_id, func.count(Question.id)).join(Question, Question.subtopic_id == Subtopic.id)
        .where(Question.status != "archived").group_by(Subtopic.topic_id)).all())
    subs = dict(db.session.execute(select(Subtopic.topic_id, func.count()).group_by(Subtopic.topic_id)).all())
    blocks = dict(db.session.execute(
        select(Subtopic.topic_id, func.count(ContentBlock.id)).join(ContentBlock, ContentBlock.subtopic_id == Subtopic.id)
        .where(ContentBlock.is_active.is_(True)).group_by(Subtopic.topic_id)).all())
    q = select(Section).order_by(Section.position, Section.id)
    sections = {s.id: {"id": s.id, "name": s.title, "lessons": []} for s in db.session.scalars(
        q.where(Section.id.in_(areas)) if areas is not None else q)}
    for t in db.session.scalars(select(Topic).where(Topic.section_id.in_(sections)).order_by(Topic.position, Topic.id)):
        sections[t.section_id]["lessons"].append({"id": t.id, "name": t.title, "published": t.is_published,
                                                  "subs": subs.get(t.id, 0), "blocks": blocks.get(t.id, 0),
                                                  "questions": questions.get(t.id, 0)})
    return list(sections.values())


def _unique(model, where, name: str, skip_id: int | None, message: str):
    q = select(model.id).where(where, func.lower(model.title) == name.lower())
    if skip_id:
        q = q.where(model.id != skip_id)
    if db.session.scalar(q.limit(1)):
        raise EditError(message)


def save_section(name, actor_id: int, section_id: int | None = None) -> Section:
    name = _name(name)
    _unique(Section, Section.id.is_not(None), name, section_id, _("Bunday bo‘lim allaqachon bor"))
    if section_id is None:
        course = db.session.scalar(select(Course).where(Course.is_active.is_(True)).order_by(Course.id).limit(1))
        if course is None:
            course = Course(slug="informatika", title="Informatika")
            db.session.add(course)
            db.session.flush()
        pos = db.session.scalar(select(func.coalesce(func.max(Section.position), -1))) + 1
        s = Section(course_id=course.id, title=name, position=pos)
        db.session.add(s)
        db.session.flush()
    else:
        s = db.session.get(Section, section_id)
        if s is None:
            raise EditError(_("Bo‘lim topilmadi"))
        s.title = name
    _audit(actor_id, "update" if section_id else "create", "section", s.id, {"title": name})
    db.session.commit()
    return s


def add_lesson(section_id: int, name, actor_id: int) -> Topic:
    """Yangi dars: nashr qilinmagan, bitta bo'sh kichik mavzu bilan."""
    name = _name(name)
    if db.session.get(Section, section_id) is None:
        raise EditError(_("Bo‘lim topilmadi"))
    _unique(Topic, Topic.section_id == section_id, name, None, _("Bu bo‘limda bunday mavzu allaqachon bor"))
    pos = db.session.scalar(select(func.coalesce(func.max(Topic.position), -1)).where(Topic.section_id == section_id)) + 1
    t = Topic(section_id=section_id, title=name, position=pos, is_published=False)
    db.session.add(t)
    db.session.flush()
    db.session.add(Subtopic(topic_id=t.id, title=name, position=0))
    _audit(actor_id, "create", "topic", t.id, {"title": name})
    db.session.commit()
    return t


def _has_questions(*where) -> bool:
    return db.session.scalar(select(Question.id).join(Subtopic, Subtopic.id == Question.subtopic_id)
                             .join(Topic, Topic.id == Subtopic.topic_id).where(*where).limit(1)) is not None


def delete_section(section_id: int, actor_id: int) -> None:
    s = db.session.get(Section, section_id)
    if s is None:
        raise EditError(_("Bo‘lim topilmadi"))
    if _has_questions(Topic.section_id == section_id):
        raise EditError(_("Bu bo‘limning savollari bor, o‘chirib bo‘lmaydi. Mavzularini nashrdan olishingiz mumkin"))
    _audit(actor_id, "delete", "section", s.id, {"title": s.title})
    db.session.execute(Section.__table__.delete().where(Section.id == section_id))
    db.session.commit()


def delete_lesson(topic_id: int, actor_id: int) -> None:
    t = db.session.get(Topic, topic_id)
    if t is None:
        raise EditError(_("Mavzu topilmadi"))
    if _has_questions(Topic.id == topic_id):
        raise EditError(_("Bu mavzuning savollari bor, o‘chirib bo‘lmaydi. Uni nashrdan olishingiz mumkin"))
    _audit(actor_id, "delete", "topic", t.id, {"title": t.title})
    db.session.execute(Topic.__table__.delete().where(Topic.id == topic_id))
    db.session.commit()


def move(kind: str, item_id: int, step: int) -> None:
    """Mavzu yoki darsni qo'shnisi bilan almashtiradi. Tartib raqamlari qayta yoziladi (0, 1, 2 …)."""
    model = {"section": Section, "topic": Topic}.get(kind)
    obj = db.session.get(model, item_id) if model else None
    if obj is None or step not in (-1, 1):
        raise EditError(_("Topilmadi"))
    q = select(model).order_by(model.position, model.id)
    rows = list(db.session.scalars(q.where(Topic.section_id == obj.section_id) if kind == "topic" else q))
    i = rows.index(obj)
    if 0 <= i + step < len(rows):
        rows[i], rows[i + step] = rows[i + step], rows[i]
    for n, r in enumerate(rows):
        r.position = n
    db.session.commit()


# ---------------- Dars ----------------

def _blocks(subtopic_ids):
    out: dict[int, list[ContentBlock]] = {}
    for b in db.session.scalars(select(ContentBlock).where(ContentBlock.subtopic_id.in_(subtopic_ids),
                                                           ContentBlock.is_active.is_(True))
                                .order_by(ContentBlock.position, ContentBlock.id)):
        out.setdefault(b.subtopic_id, []).append(b)
    return out


def _rev(t: Topic, subs, blocks) -> str:
    """Dars holatining izi: hamma qatorlar id'si va oxirgi o'zgarish vaqti."""
    parts: list[tuple[int, datetime]] = [(t.id, t.updated_at), *((s.id, s.updated_at) for s in subs),
                                         *((b.id, b.updated_at) for bs in blocks.values() for b in bs)]
    return hashlib.sha256(repr([(i, u.timestamp()) for i, u in parts]).encode()).hexdigest()[:16]


def lesson(topic_id: int) -> dict | None:
    t = db.session.get(Topic, topic_id)
    if t is None:
        return None
    subs = list(db.session.scalars(select(Subtopic).where(Subtopic.topic_id == t.id).order_by(Subtopic.position, Subtopic.id)))
    blocks = _blocks([s.id for s in subs])
    counts = dict(db.session.execute(select(Question.subtopic_id, func.count()).where(
        Question.subtopic_id.in_([s.id for s in subs]), Question.status != "archived").group_by(Question.subtopic_id)).all())
    return {"id": t.id, "section_id": t.section_id, "name": t.title, "minutes": t.est_minutes, "published": t.is_published,
            "rev": _rev(t, subs, blocks),
            "code": t.code,
            "subs": [{"id": s.id, "code": s.code, "name": s.title, "weight": s.weight, "generators": list(s.generators or []),
                      "questions": counts.get(s.id, 0),
                      "blocks": [{"id": b.id, "kind": b.kind, "data": _to_form(b.kind, b.data or {}),
                                  **({"svg": b.data["svg"]} if b.kind == "mermaid" and (b.data or {}).get("svg") else {})}
                                 for b in blocks.get(s.id, [])]}
                     for s in subs]}


def _to_form(kind: str, d: dict) -> dict:
    """Bazadagi data → muharrir maydonlari (jadval — matn ko'rinishida, birinchi qator sarlavha)."""
    if kind == "table":
        rows = ([d["head"]] if d.get("head") else []) + (d.get("rows") or [])
        return {"title": d.get("title", ""), "body": "\n".join(" | ".join(str(c) for c in r) for r in rows), "head": bool(d.get("head")),
                "say": [x if isinstance(x, str) else "" for x in d.get("say") or []]}
    if kind == "links":
        return {"links": [{"title": x.get("title", ""), "url": x.get("url", "")} for x in d.get("links", [])]}
    if kind == "quiz":
        return _quiz_form(d)
    if kind in EDITABLE:
        keys = {"text": ("title", "body"), "code": ("title", "code", "lang"), "image": ("title", "src", "alt", "caption"),
                "mermaid": ("title", "code", "alt", "fig"), "formula": ("title", "tex"), "video": ("title", "url"),
                "callout": ("title", "body"), "sandbox": ("title", "lang", "code", "izoh")}[kind]
        out = {k: d.get(k) or "" for k in keys}
        if kind == "callout" and not out["body"]:
            out["body"] = d.get("text") or ""
        if kind in TM_KINDS:
            out["say"] = [x if isinstance(x, str) else "" for x in d.get("say") or []]
        return out
    return {"title": d.get("title", "")}


def _s(d: dict, key: str, limit: int = TEXT_MAX) -> str:
    v = d.get(key)
    return v.strip()[:limit] if isinstance(v, str) else ""


def _https(url: str, message: str) -> str:
    if not url.startswith("https://") or len(url) > 500 or re.search(r"\s", url):
        raise EditError(message)
    return url


def _say(value) -> list[str]:
    """Ssenariy: qatorlar ro'yxati (bo'sh — avtomatik matn); oxiridagi bo'sh qatorlar olib tashlanadi."""
    items = [" ".join(x.split())[:SAY_MAX] if isinstance(x, str) else "" for x in (value if isinstance(value, list) else [])]
    if len(items) > SAY_ITEMS:
        raise EditError(_("Ssenariy juda uzun: %(n)s tadan ko‘p bo‘lak", n=SAY_ITEMS))
    while items and not items[-1]:
        items.pop()
    return items


def _clean(kind: str, d: dict, old: dict) -> dict:
    """Muharrir maydonlari → bazadagi data. Muharrirda yo'q kalitlar (masalan, svg) saqlanadi."""
    if kind in TM_KINDS:
        say = _say(d.get("say"))
        out = _clean_fields(kind, {k: v for k, v in d.items() if k != "say"}, {k: v for k, v in old.items() if k != "say"})
        return {**out, "say": say} if say else out
    return _clean_fields(kind, d, old)


def _clean_fields(kind: str, d: dict, old: dict) -> dict:
    if kind == "table":
        rows = [[c.strip()[:500] for c in line.split("|")] for line in _s(d, "body").split("\n") if line.strip()][:60]
        if not rows:
            raise EditError(_("Jadval bo‘sh"))
        width = min(12, max(len(r) for r in rows))
        rows = [(r + [""] * width)[:width] for r in rows]
        out = {"rows": rows[1:], "head": rows[0]} if d.get("head") and len(rows) > 1 else {"rows": rows}
        return {**({"title": _s(d, "title", 200)} if _s(d, "title") else {}), **out}
    if kind == "links":
        links = [{"title": _s(x, "title", 200) or _s(x, "url", 200), "url": _https(_s(x, "url"), _("Havola https:// bilan boshlansin"))}
                 for x in (d.get("links") or [])[:20] if isinstance(x, dict) and (_s(x, "url") or _s(x, "title"))]
        if not links:
            raise EditError(_("Havola kiriting yoki blokni o‘chiring"))
        return {"links": links}
    if kind == "quiz":
        return _quiz(d)
    need = {"text": "body", "code": "code", "image": "src", "mermaid": "code", "formula": "tex", "video": "url", "callout": "body",
            "sandbox": "code"}[kind]
    out = {k: _s(d, k, CODE_MAX if k in ("code", "tex") else (TEXT_MAX if k == "body" else 300)) for k in _to_form(kind, {}) if k != "say"}
    if kind == "sandbox" and out.get("lang") not in SANDBOX_LANGS:
        raise EditError(_("Kod muhiti: tilni tanlang va kod yozing"))
    if kind in ("code", "mermaid", "sandbox"):          # kodda boshidagi bo'sh joylar ahamiyatli
        out["code"] = (d.get("code") if isinstance(d.get("code"), str) else "").strip("\n")[:CODE_MAX]
    if not out[need].strip() and not (kind == "mermaid" and old.get("svg")):     # tayyor SVG bor — matni shart emas
        raise EditError({"image": _("Rasmni yuklang"), "video": _("Video havolasini kiriting")}.get(kind, _("Blok bo‘sh")))
    if kind == "video":
        _https(out["url"], _("Video havolasi https:// bilan boshlansin"))
    if kind == "image":
        if not _IMG.fullmatch(out["src"]) or ".." in out["src"]:
            raise EditError(_("Rasmni qayta yuklang"))
        if not out["alt"]:
            raise EditError(_("Rasm tavsifini yozing (ko‘zi ojizlar uchun)"))
    out = {k: v for k, v in out.items() if v}
    keep = {k: v for k, v in old.items() if k not in _to_form(kind, {}) and k not in ("text", "say")}
    if kind == "mermaid" and out.get("fig"):             # sodda matnli chizma (media.DRAWINGS) — server o'zi chizadi
        from . import media
        try:
            media.drawing_data(out["fig"], out["code"])
        except ValueError as e:
            raise EditError(_("Chizma: %(e)s", e=str(e))) from None
        keep.pop("svg", None)
    elif kind == "mermaid" and (old.get("code") != out.get("code") or old.get("fig")):
        keep.pop("svg", None)                           # eski chizma yangi sxemaga mos emas
        # Saytda sxema faqat tayyor SVG bilan chizma bo'ladi: AI qoralamasidagi SVG (matni o'sha bo'lsa) yoki qayta chizish
        from . import ai_drafts
        svg = d.get("svg") if ai_drafts.valid_svg(d.get("svg")) and d.get("svg_src") == ai_drafts.svg_src(out.get("code", "")) else None
        svg = svg or (ai_drafts.render_svg(out["code"]) if out.get("code") else None)
        if svg:
            keep["svg"] = svg
    return {**keep, **out}


def _quiz_form(d: dict) -> dict:
    """Mashq (quiz) → muharrir maydonlari. Hamma turdagi maydonlar bor (tur almashsa kiritilgani yo'qolmaydi);
    ro'yxatlar matn ko'rinishida: har qator — bitta element."""
    def strs(v):
        return [x if isinstance(x, str) else "" for x in (v if isinstance(v, list) else [])]
    t = d.get("type") if d.get("type") in QUIZ_TYPES else "choice"
    opts = strs(d.get("options")) if t == "choice" else []
    why = strs(d.get("why"))
    reply = d.get("answer") if isinstance(d.get("answer"), str) else ""
    return {"type": t, "title": d.get("title") or "", "question": d.get("question") or "",
            "options": opts or ["", "", ""], "answer": d.get("answer") if isinstance(d.get("answer"), int) else 0,
            "why": (why + [""] * len(opts or ["", "", ""]))[:len(opts or ["", "", ""])],
            "idk": bool(d.get("idk")), "later": bool(d.get("later")),
            "text": d.get("text") or "", "lang": d.get("lang") or "", "code": d.get("code") or "",
            "choices_t": "\n".join(" | ".join(strs(c)) for c in d.get("choices") or [] if isinstance(c, list)),
            "lines_t": "\n".join(strs(d.get("lines"))), "reply": reply,
            "level": d.get("level") if d.get("level") in (1, 2, 3) else 1,
            "accept_t": "\n".join(strs(d.get("accept"))), "hints_t": "\n".join(strs(d.get("hints"))),
            "errors_t": "\n".join(f"{e.get('answer', '')} => {e.get('why', '')}" for e in d.get("errors") or []
                                  if isinstance(e, dict)),
            "solution": d.get("solution") or ""}


def _one(v, limit: int) -> str:
    return " ".join(v.split())[:limit] if isinstance(v, str) else ""


def _block_text(v, limit: int = QUIZ_TEXT) -> str:
    """Qatorlari saqlanadigan matn (kod, yechim): oxiridagi bo'shliqlar olinadi."""
    return "\n".join(x.rstrip() for x in v.strip("\n").split("\n"))[:limit] if isinstance(v, str) else ""


def _rows(v, limit: int = 300) -> list[str]:
    return [x for x in (_one(r, limit) for r in (v if isinstance(v, str) else "").split("\n")) if x]


def _quiz(d: dict) -> dict:
    """Mashq: turi bo'yicha tekshiriladi. Oddiy variantli savol avvalgi ko'rinishda saqlanadi (type yozilmaydi)."""
    t = d.get("type") if d.get("type") in QUIZ_TYPES else "choice"
    title = _one(d.get("title"), 120)
    question = "\n".join(" ".join(x.split()) for x in _s(d, "question").split("\n")).strip()[:QUIZ_Q]
    head = {"type": t, **({"title": title} if title else {})}
    lang = _one(d.get("lang"), 30)
    if t == "choice":
        return _quiz_choice(d, question, title)
    if t == "fill":
        text = _block_text(d.get("text"))
        blanks = _BLANK.findall(text)
        if not blanks:
            raise EditError(_("Bo‘sh joyni [[javob]] ko‘rinishida belgilang"))
        if len(blanks) > QUIZ_BLANKS:
            raise EditError(_("Bo‘sh joylar %(n)s tadan oshmasin", n=QUIZ_BLANKS))
        out = head | {"question": question, "text": text, **({"lang": lang} if lang else {})}
        rows = [[_one(x, QUIZ_OPT) for x in r.split("|") if _one(x, QUIZ_OPT)] for r in _s(d, "choices_t").split("\n") if r.strip()]
        if rows:
            if len(rows) != len(blanks):
                raise EditError(_("Variantlar qatorlari soni bo‘sh joylar soniga teng bo‘lsin (%(n)s ta)", n=len(blanks)))
            for r, b in zip(rows, blanks):
                if len(r) < 2 or b.split("|")[0].strip() not in r:
                    raise EditError(_("Har bo‘sh joy variantlarida kamida 2 ta variant va to‘g‘ri javob bo‘lsin"))
            out["choices"] = rows
        return out
    if t == "order":
        lines = [x.rstrip()[:QUIZ_OPT] for x in _s(d, "lines_t").split("\n") if x.strip()]
        if not 3 <= len(lines) <= QUIZ_LINES or len(set(lines)) != len(lines):
            raise EditError(_("Tartiblash uchun %(a)s–%(b)s ta har xil qator yozing", a=3, b=QUIZ_LINES))
        return head | {"question": question, "lines": lines, **({"lang": lang} if lang else {})}
    if not question:
        raise EditError(_("Mashq savolini yozing"))
    reply = _block_text(d.get("reply")).strip()
    if t == "self":
        if not reply:
            raise EditError(_("Namunaviy javobni yozing"))
        code = _block_text(d.get("code"))
        return head | {"question": question, **({"code": code, "lang": lang} if code.strip() else {}), "answer": reply}
    answer = _one(d.get("reply"), 200)                      # task: qisqa aniq javob
    if not answer:
        raise EditError(_("Masalaning to‘g‘ri javobini yozing"))
    errors = []
    for r in _s(d, "errors_t").split("\n"):
        a, _sep, why = r.partition("=>")
        if _one(a, 200) and _one(why, 400):
            errors.append({"answer": _one(a, 200), "why": _one(why, 400)})
    out = head | {"level": d.get("level") if d.get("level") in (1, 2, 3) else 1, "question": question, "answer": answer,
                  "accept": _rows(d.get("accept_t"), 200)[:6], "hints": _rows(d.get("hints_t"), 600)[:3],
                  "errors": errors[:4], "solution": _block_text(d.get("solution")).strip()}
    return {k: v for k, v in out.items() if v or k in ("level", "type")}


def _quiz_choice(d: dict, question: str, title: str) -> dict:
    """Variantli savol: bo'sh variantlar tashlanadi, to'g'ri javob raqami va izohlar qolganlar ichida qayta hisoblanadi."""
    if not question:
        raise EditError(_("Savol matnini yozing"))
    raw = d.get("options") if isinstance(d.get("options"), list) else []
    why_raw = d.get("why") if isinstance(d.get("why"), list) else []
    answer = d.get("answer") if isinstance(d.get("answer"), int) and not isinstance(d.get("answer"), bool) else -1
    options, why, right = [], [], -1
    for i, x in enumerate(raw[:QUIZ_MAX + 4]):
        text = _one(x, QUIZ_OPT)
        if not text:
            continue
        if i == answer:
            right = len(options)
        options.append(text)
        why.append(_one(why_raw[i] if i < len(why_raw) else "", 400))
    if not QUIZ_MIN <= len(options) <= QUIZ_MAX:
        raise EditError(_("Savolda %(a)s–%(b)s ta variant bo‘lsin", a=QUIZ_MIN, b=QUIZ_MAX))
    if len(set(o.casefold() for o in options)) != len(options):
        raise EditError(_("Variantlar takrorlanmasin"))
    if right < 0:
        raise EditError(_("To‘g‘ri javobni belgilang"))
    out = {"question": question, "options": options, "answer": right}
    extra = {**({"title": title} if title else {}), **({"why": why} if any(why) else {}),
             **({"idk": True} if d.get("idk") else {}), **({"later": True} if d.get("later") else {})}
    return ({"type": "choice"} | out | extra) if extra else out


def save_lesson(topic_id: int, payload: dict, actor_id: int) -> dict:
    """Darsni butunlay saqlaydi. Natija — lesson() ko'rinishi (yangi rev bilan). Xato — EditError / Conflict."""
    t = db.session.scalar(select(Topic).where(Topic.id == topic_id).with_for_update())
    if t is None:
        raise EditError(_("Mavzu topilmadi"))
    subs = {s.id: s for s in db.session.scalars(select(Subtopic).where(Subtopic.topic_id == t.id)
                                                .order_by(Subtopic.position, Subtopic.id))}
    blocks = _blocks(list(subs))
    if payload.get("rev") != _rev(t, subs.values(), blocks):
        raise Conflict(_("Mavzu orada boshqa joyda o‘zgartirilgan. Sahifani yangilab, o‘zgarishlaringizni qayta kiriting"))
    incoming = payload.get("subs")
    if not isinstance(incoming, list) or not incoming or not all(isinstance(x, dict) for x in incoming):
        raise EditError(_("Kamida bitta dars bo‘lsin"))
    if len(incoming) > SUBS_MAX:
        raise EditError(_("Darslar juda ko‘p"))

    t.title = _name(payload.get("name"))
    _unique(Topic, Topic.section_id == t.section_id, t.title, t.id, _("Bu bo‘limda bunday mavzu allaqachon bor"))
    m = payload.get("minutes")
    t.est_minutes = m if isinstance(m, int) and not isinstance(m, bool) and 1 <= m <= 600 else None
    names, keep_subs = set(), set()
    for pos, x in enumerate(incoming):
        name = _name(x.get("name"))
        if name.lower() in names:
            raise EditError(_("«%(n)s» darsi ikki marta", n=name))
        names.add(name.lower())
        s = subs.get(x.get("id"))
        if s is None:
            # Mavzu konspekti (AI qoralamasidan): kodi «<mavzu>.K», testlarga kirmaydi; mavzuda bitta
            from .ai_drafts import konspekt_code
            k = konspekt_code(t.code) if t.code and x.get("code") == konspekt_code(t.code) else None
            if k and db.session.scalar(select(Subtopic.id).where(Subtopic.code == k)):
                raise EditError(_("Mavzu konspekti allaqachon bor"))
            s = Subtopic(topic_id=t.id, title=name, position=pos, code=k, **({"weight": 0} if k else {}))
            db.session.add(s)
            db.session.flush()
        keep_subs.add(s.id)
        w = x.get("weight")
        s.title, s.position = name, pos
        s.weight = w if isinstance(w, int) and not isinstance(w, bool) and 0 <= w <= 50 else s.weight
        if s.code and s.code.endswith(".K"):            # mavzu konspekti testlarga kirmaydi
            s.weight = 0
        gens = x.get("generators") if isinstance(x.get("generators"), list) else []
        s.generators = [g for g in TEMPLATES if g in gens]
        _save_blocks(s, x.get("blocks"), {b.id: b for b in blocks.get(s.id, [])}, actor_id)
    for sid in subs.keys() - keep_subs:
        if _has_questions(Subtopic.id == sid):
            raise EditError(_("«%(n)s» darsining savollari bor, o‘chirib bo‘lmaydi", n=subs[sid].title))
        db.session.execute(Subtopic.__table__.delete().where(Subtopic.id == sid))
        db.session.expunge(subs[sid])
    published = bool(payload.get("published"))
    if published and not t.is_published:
        db.session.flush()
        if not db.session.scalar(select(ContentBlock.id).join(Subtopic, Subtopic.id == ContentBlock.subtopic_id)
                                 .where(Subtopic.topic_id == t.id, ContentBlock.is_active.is_(True)).limit(1)) \
                and not _has_questions(Topic.id == t.id):
            raise EditError(_("Bo‘sh mavzuni nashr qilib bo‘lmaydi: blok yoki savol qo‘shing"))
    t.is_published = published
    _audit(actor_id, "update", "topic", t.id, {"title": t.title, "published": published})
    db.session.commit()
    return lesson(topic_id)


def _save_blocks(s: Subtopic, incoming, existing: dict[int, ContentBlock], actor_id: int) -> None:
    incoming = incoming if isinstance(incoming, list) else []
    if len(incoming) > BLOCKS_MAX:
        raise EditError(_("«%(n)s»: bloklar juda ko‘p", n=s.title))
    kept = set()
    for pos, x in enumerate(incoming):
        if not isinstance(x, dict):
            raise EditError(_("Blok noto‘g‘ri"))
        b = existing.get(x.get("id"))
        kind = b.kind if b is not None else x.get("kind")
        if b is not None and kind not in EDITABLE:      # muharrir bilmaydigan blok: faqat tartibi o'zgaradi
            b.position = pos
            kept.add(b.id)
            continue
        if kind not in EDITABLE:
            raise EditError(_("Blok turi noto‘g‘ri"))
        try:
            data = _clean(kind, x.get("data") if isinstance(x.get("data"), dict) else {}, (b.data or {}) if b is not None else {})
        except EditError as e:
            raise EditError(f"{s.title}, {pos + 1}-{_('blok')}: {e}") from None
        if b is not None and "part" in (b.data or {}):       # material chegarasi (22.12) — muharrirda ko'rinmaydi
            data["part"] = b.data["part"]
        if b is None:
            b = ContentBlock(subtopic_id=s.id, kind=kind, position=pos, data=data, content_hash=_hash(kind, data), author_id=actor_id)
            db.session.add(b)
            db.session.flush()
        else:
            if data != b.data:
                b.data, b.version, b.content_hash = data, b.version + 1, _hash(kind, data)
            b.position = pos
        kept.add(b.id)
    for bid in existing.keys() - kept:
        db.session.delete(existing[bid])


# ---------------- Dars matni: bitta darsning bloklari (20.12, ekspert dars sahifasi) ----------------
# Matnli darsda o'quvchi shu bloklarni o'qiydi (lesson_flow.material). Har blok alohida forma bilan saqlanadi;
# tekshiruv — muharrirdagi bilan bir xil (_clean_fields): rasm tavsifi shart, sxema SVG'ga chiziladi va h.k.

LESSON_KINDS = ("text", "image", "mermaid", "table", "formula", "code", "sandbox", "callout")
THEORY_SKIP = ("quiz", "example")                         # mashq va misol — dars matniga o'tmaydi


def lesson_blocks(subtopic_id: int) -> list[dict]:
    """Darsning bloklari: {"id", "kind", "data", "form"} — form muharrir maydonlari (ssenariysiz)."""
    rows = db.session.scalars(select(ContentBlock).where(ContentBlock.subtopic_id == subtopic_id, ContentBlock.is_active.is_(True))
                              .order_by(ContentBlock.position, ContentBlock.id)).all()
    return [{"id": b.id, "kind": b.kind, "data": b.data or {}, "editable": b.kind in LESSON_KINDS,
             "form": {k: v for k, v in _to_form(b.kind, b.data or {}).items() if k != "say"}} for b in rows]


def save_block(subtopic_id: int, kind: str, fields: dict, actor_id: int, block_id: int | None = None) -> ContentBlock:
    """Blok qo'shish (block_id yo'q — oxiriga) yoki tahrirlash. EditError — maydonlar noto'g'ri."""
    b = db.session.get(ContentBlock, block_id) if block_id else None
    if block_id and (b is None or b.subtopic_id != subtopic_id):
        raise EditError(_("Blok topilmadi"))
    kind = b.kind if b is not None else kind
    if kind not in LESSON_KINDS:
        raise EditError(_("Blok turi noto‘g‘ri"))
    old = (b.data or {}) if b is not None else {}
    data = _clean_fields(kind, fields, old)
    data.update({k: old[k] for k in ("tur", "manba", "part", "tips") if k in old})   # kelib chiqish belgilari (types_to_blocks, lesson_text)
    if b is not None and old.get("say"):                     # eski ssenariy (o'qituvchi rejimi) endi kerak emas
        data.pop("say", None)
    if b is None:
        n = db.session.scalar(select(func.count()).select_from(ContentBlock).where(ContentBlock.subtopic_id == subtopic_id)) or 0
        if n >= BLOCKS_MAX:
            raise EditError(_("Bloklar juda ko‘p"))
        last = db.session.scalar(select(func.max(ContentBlock.position)).where(ContentBlock.subtopic_id == subtopic_id))
        b = ContentBlock(subtopic_id=subtopic_id, kind=kind, position=(last if last is not None else -1) + 1, data=data,
                         content_hash=_hash(kind, data), author_id=actor_id)
        db.session.add(b)
        db.session.flush()
        _audit(actor_id, "create", "content_blocks", b.id, {"kind": kind})
    elif data != b.data:
        b.data, b.version, b.content_hash = data, b.version + 1, _hash(kind, data)
        _audit(actor_id, "update", "content_blocks", b.id, {"version": b.version})
    return b


# ---- Materiallar (22.12): o'quvchi ko'radigan kartalar. Tartib yoki tarkib o'zgarganda darsning hamma blokida chegara aniq
# yoziladi (data.part, _store) — keyin sarlavha yoki blok o'zgarsa ham materiallar o'zidan-o'zi qo'shilib yoki bo'linib ketmaydi.

def materials(subtopic_id: int) -> list[dict]:
    """Ekspert dars sahifasi: o'quvchidagi bilan bir xil bo'lingan materiallar [{"id", "title", "blocks"}]; blok — lesson_blocks
    dagi kabi, o'quvchiga ko'rsatilmaydigani hidden=True."""
    from .lesson_flow import parts_of
    return parts_of(lesson_blocks(subtopic_id), with_hidden=True)


def materials_view(subtopic_id: int, types: list) -> list[dict]:
    """materials + har materialning tiplari ("tips", "tips_set" — ekspert belgilagan) va bankdan tuzilgan javoblari ("qa")."""
    from . import lesson_tips
    parts = lesson_tips.attach(materials(subtopic_id), types)
    for p in parts:
        p["tips_set"] = any((b["data"].get("tips") or []) for b in p["blocks"])
    return parts


def _groups(subtopic_id: int) -> list[list[ContentBlock]]:
    return [[db.session.get(ContentBlock, x["id"]) for x in p["blocks"]] for p in materials(subtopic_id)]


def _store(subtopic_id: int, groups: list[list[ContentBlock]]) -> None:
    """Tartib va material chegaralarini yozadi; yashirilgan (is_active = False) bloklar oxirida qoladi."""
    from .lesson_flow import NO_MATERIAL
    pos = 0
    for g in groups:
        head = next((b for b in g if b.kind not in NO_MATERIAL), None)
        for b in g:
            if (b.data or {}).get("part") is not (b is head):
                b.data = {**(b.data or {}), "part": b is head}
            b.position = pos
            pos += 1
    for b in db.session.scalars(select(ContentBlock).where(ContentBlock.subtopic_id == subtopic_id, ContentBlock.is_active.is_(False))
                                .order_by(ContentBlock.position, ContentBlock.id)).all():
        b.position = pos
        pos += 1
    db.session.flush()


def _group_of(groups: list[list[ContentBlock]], block_id: int) -> int | None:
    return next((i for i, g in enumerate(groups) if any(b.id == block_id for b in g)), None)


def add_material(subtopic_id: int, fields: dict, actor_id: int, kind: str = "text") -> ContentBlock:
    """Yangi material (oxiriga): sarlavha va tanlangan usul — matn, rasm, chizma, jadval, formula, kod, kod muhiti yoki eslatma.
    Matndan boshqasida tushuntirish (fields.intro) ixtiyoriy — berilsa, avval shu matn turadi. Birinchi blokni qaytaradi."""
    title = _s(fields, "title", 200)
    if not title:
        raise EditError(_("Material sarlavhasini kiriting"))
    groups = _groups(subtopic_id)
    new = []
    if kind != "text" and _s(fields, "intro"):
        new.append(save_block(subtopic_id, "text", {"title": title, "body": fields["intro"]}, actor_id))
        fields = {**fields, "title": ""}
    new.append(save_block(subtopic_id, kind, fields, actor_id))
    _store(subtopic_id, groups + [new])
    return new[0]


def add_to_material(subtopic_id: int, material_id: int, kind: str, fields: dict, actor_id: int) -> ContentBlock:
    """Blokni shu materialning oxiriga qo'shadi (material_id — materialdagi istalgan blok)."""
    groups = _groups(subtopic_id)
    i = _group_of(groups, material_id)
    if i is None:
        raise EditError(_("Material topilmadi"))
    b = save_block(subtopic_id, kind, fields, actor_id)
    groups[i].append(b)
    _store(subtopic_id, groups)
    return b


def move_material(block_id: int, step: int) -> None:
    b = db.session.get(ContentBlock, block_id)
    groups = _groups(b.subtopic_id) if b is not None else []
    i = _group_of(groups, block_id)
    j = None if i is None else i + (1 if step > 0 else -1)
    if j is not None and 0 <= j < len(groups):
        groups[i], groups[j] = groups[j], groups[i]
        _store(b.subtopic_id, groups)


def set_tips(block_id: int, tip_ids: list[int], actor_id: int) -> None:
    """Material qaysi tiplarga tegishli (22.12): dars testida shu tipdan yiqilgan o'quvchiga shu material ko'rsatiladi.
    Bo'sh ro'yxat — avtomatik aniqlanadi (lesson_tips.link)."""
    from ..models import ProblemType
    b = db.session.get(ContentBlock, block_id)
    groups = _groups(b.subtopic_id) if b is not None else []
    i = _group_of(groups, block_id)
    if i is None:
        return
    own = set(db.session.scalars(select(ProblemType.id).where(ProblemType.subtopic_id == b.subtopic_id)))
    tips = sorted(set(tip_ids) & own)
    _store(b.subtopic_id, groups)                         # chegaralar aniq bo'lsin — belgi boshqa materialga o'tib ketmasin
    head = next((x for x in groups[i] if (x.data or {}).get("part")), groups[i][0])
    for x in groups[i]:
        data = {k: v for k, v in (x.data or {}).items() if k != "tips"}
        if x is head and tips:
            data["tips"] = tips
        if data != x.data:
            x.data = data
    _audit(actor_id, "tips", "content_blocks", head.id, {"tips": tips})


def delete_material(block_id: int, actor_id: int) -> None:
    """Material hamma bloklari bilan o'chiriladi."""
    b = db.session.get(ContentBlock, block_id)
    groups = _groups(b.subtopic_id) if b is not None else []
    i = _group_of(groups, block_id)
    if i is None:
        return
    sid, gone = b.subtopic_id, groups.pop(i)
    for x in gone:
        _audit(actor_id, "delete", "content_blocks", x.id, {"kind": x.kind})
        db.session.delete(x)
    _store(sid, groups)


def delete_block(block_id: int, actor_id: int) -> None:
    b = db.session.get(ContentBlock, block_id)
    if b is None:
        return
    sid, groups = b.subtopic_id, _groups(b.subtopic_id)
    _audit(actor_id, "delete", "content_blocks", b.id, {"kind": b.kind})
    db.session.delete(b)
    _store(sid, [g for g in ([x for x in g if x is not b] for g in groups) if g])


def move_block(block_id: int, step: int) -> None:
    """Material ichida bir qadam; chetdagi blok qo'shni materialga o'tadi: tepaga — oldingisining oxiriga, pastga —
    keyingisining birinchi blokidan (sarlavhasidan) keyin."""
    b = db.session.get(ContentBlock, block_id)
    if b is None:
        return
    groups = _groups(b.subtopic_id)
    i = _group_of(groups, block_id)
    if i is None:
        return
    g = groups[i]
    k = g.index(b)
    j = k + (1 if step > 0 else -1)
    if 0 <= j < len(g):
        g[k], g[j] = g[j], g[k]
    elif step < 0 and i > 0:
        groups[i - 1].append(g.pop(k))
    elif step > 0 and i + 1 < len(groups):
        groups[i + 1].insert(1, g.pop(k))
    else:
        return
    _store(b.subtopic_id, [x for x in groups if x])


def types_to_blocks(subtopic_ids=None, actor_id: int | None = None) -> dict:
    """20.12: masala turlarining nazariyasi → «Dars matni» bloklari (bir martalik; qayta chaqirish xavfsiz).

    Har tur bir marta aylantiriladi (blok data.tur = tur id). Turning birinchi matn blokiga tur nomi sarlavha bo'ladi,
    eski sarlavhasi matn boshiga o'tadi. Mashq (quiz) va misol bloklari o'tmaydi; qoralama turlar o'tkazib yuboriladi.
    Turlarning o'zi va savollar o'zgarmaydi. Natija: {"darslar", "turlar", "bloklar"}."""
    from ..models import ProblemType
    q = select(ProblemType).where(ProblemType.is_draft.is_(False)).order_by(ProblemType.subtopic_id, ProblemType.position, ProblemType.id)
    if subtopic_ids is not None:
        q = q.where(ProblemType.subtopic_id.in_(list(subtopic_ids)))
    done = {int(t) for t in db.session.scalars(select(ContentBlock.data["tur"].astext).where(ContentBlock.data.has_key("tur"))) if t}
    out = {"darslar": set(), "turlar": 0, "bloklar": 0}
    pos: dict[int, int] = {}
    for pt in db.session.scalars(q):
        if pt.id in done:
            continue
        theory = [b for b in pt.theory or [] if isinstance(b, dict) and b.get("kind") in BLOCK_KINDS and b.get("kind") not in THEORY_SKIP]
        if not theory:
            continue
        sid = pt.subtopic_id
        if sid not in pos:
            last = db.session.scalar(select(func.max(ContentBlock.position)).where(ContentBlock.subtopic_id == sid))
            pos[sid] = last if last is not None else -1
        titled = False
        for b in theory:
            data = dict(b.get("data") or {})
            if not titled and b["kind"] in ("text", "callout"):
                old, body = (data.get("title") or "").strip(), (data.get("body") or data.get("text") or "").strip()
                data["title"], data["body"] = pt.title, (f"{old}: {body}" if old and body else old or body)
                data.pop("text", None)
                titled = True
            data["tur"] = pt.id
            pos[sid] += 1
            db.session.add(ContentBlock(subtopic_id=sid, kind=b["kind"], position=pos[sid], data=data,
                                        content_hash=_hash(b["kind"], data), author_id=actor_id))
            out["bloklar"] += 1
        out["turlar"] += 1
        out["darslar"].add(sid)
    if out["turlar"]:
        _audit(actor_id, "types_to_blocks", "content_blocks", "-", {"turlar": out["turlar"], "bloklar": out["bloklar"]})
    return {**out, "darslar": len(out["darslar"])}

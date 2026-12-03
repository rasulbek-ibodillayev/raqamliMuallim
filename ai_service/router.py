"""Provayderlar zanjiri: kesh → foydalanuvchi limiti → profil bo'yicha bo'g'inlar (limit, chetlatish, navbat) → kesh.

Qoidalar (talablar-va-yechimlar.md, 2 va 2a):
- 429 / 5xx / timeout — bo'g'in `Retry-After`gacha (bo'lmasa 60 s, har safar ikki baravar, 1 soatgacha) chetlatiladi, keyingisiga o'tiladi;
- 401 / 403 — butun provayder o'chiriladi (kalit izi bilan: kalit almashtirilsa o'zi yoqiladi), holat sahifasida ko'rinadi;
- 400 va buzuq javob — shu so'rov shu bo'g'inga qayta yuborilmaydi, keyingisi sinaladi;
- daqiqalik/kunlik limit hisoblagichi bazada (worker'lar uchun umumiy); joy bo'lmasa keyingi bo'g'in,
  hammasi band bo'lsa `queue_wait` soniyagacha kutiladi, keyin Busy (sayt «navbatda» deydi).
"""
import hashlib
import json
import logging
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from . import client, privacy
from .config import Config, Target

log = logging.getLogger("ai_service.router")

BASE_COOLDOWN = 60
MAX_COOLDOWN = 3600
MAX_TRANSIENT_COOLDOWN = 600       # 503/timeout tez tiklanadi: 429 dagidek bir soat kutilmaydi


class UserLimit(Exception):
    """Foydalanuvchining kunlik limiti tugadi."""


class Busy(Exception):
    """Hamma bo'g'in band yoki chetlatilgan, kutish muddati tugadi."""

    def __init__(self, retry_after: int):
        super().__init__(f"band, {retry_after} s dan keyin")
        self.retry_after = retry_after


class Unavailable(Exception):
    """Zanjirdagi hech bir bo'g'in javob bermadi (kalit yo'q, o'chirilgan yoki hammasi xato qaytardi)."""


@dataclass
class Request:
    profile: str
    messages: list[dict]
    kind: str = "chat"
    user_hash: str | None = None
    json_mode: bool = False
    required_keys: tuple[str, ...] = ()
    cache: bool = True
    cache_ttl_days: float | None = 30
    topic_id: int | None = None
    prompt_version: str = ""
    max_tokens: int = 1024
    temperature: float = 0.3


def cache_key(req: Request) -> str:
    raw = json.dumps([req.kind, req.profile, req.prompt_version, req.json_mode, sorted(req.required_keys), req.messages],
                     ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def _now() -> datetime:
    return datetime.now(timezone.utc)


# --- holat va hisoblagichlar ------------------------------------------------------------------------------------------

def _states(conn, names: list[str]) -> dict[str, dict]:
    rows = conn.execute("SELECT name, cooldown_until, fails, disabled_key FROM provider_state WHERE name = ANY(%s)", (names,))
    return {r["name"]: r for r in rows}


def blocked(cfg: Config, target: Target, states: dict[str, dict], now: datetime) -> tuple[str, datetime | None] | None:
    """Bo'g'in nega ishlatilmaydi: (no_key | paid | disabled | cooldown, qachongacha) yoki None."""
    reason = cfg.usable(target)
    if reason:
        return reason, None
    prov = states.get(target.provider)
    if prov and prov["disabled_key"] == cfg.providers[target.provider].key_fingerprint:
        return "disabled", None
    st = states.get(target.id)
    if st and st["cooldown_until"] and st["cooldown_until"] > now:
        return "cooldown", st["cooldown_until"]
    return None


def _acquire(conn, target: Target, now: datetime) -> bool:
    """Daqiqalik va kunlik limitdan joy oladi (ikkalasi birga yoki hech biri)."""
    windows = [("d", now.replace(hour=0, minute=0, second=0, microsecond=0), target.rpd),
               ("m", now.replace(second=0, microsecond=0), target.rpm)]
    windows = [w for w in windows if w[2]]
    if not windows:
        return True
    try:
        with conn.transaction():
            for win, bucket, limit in windows:
                row = conn.execute(
                    "INSERT INTO provider_counters (target, win, bucket, n) VALUES (%s, %s, %s, 1) "
                    "ON CONFLICT (target, win, bucket) DO UPDATE SET n = provider_counters.n + 1 "
                    "WHERE provider_counters.n < %s RETURNING n", (target.id, win, bucket, limit)).fetchone()
                if row is None:
                    raise _Full
    except _Full:
        return False
    return True


class _Full(Exception):
    pass


def _cooldown(conn, name: str, retry_after: float | None, error: str, max_s: float = MAX_COOLDOWN) -> None:
    conn.execute(
        "INSERT INTO provider_state AS s (name, cooldown_until, fails, last_error, updated_at) "
        "VALUES (%(n)s, now() + make_interval(secs => COALESCE(%(ra)s, %(base)s)), 1, %(e)s, now()) "
        "ON CONFLICT (name) DO UPDATE SET fails = s.fails + 1, last_error = %(e)s, updated_at = now(), "
        "cooldown_until = now() + make_interval(secs => COALESCE(%(ra)s, LEAST(%(max)s, %(base)s * power(2, LEAST(s.fails, 6)))))",
        {"n": name, "ra": retry_after, "base": BASE_COOLDOWN, "max": max_s, "e": error[:200]})


def _disable(conn, provider: str, fingerprint: str, error: str) -> None:
    log.error("AI provayder o'chirildi (kalit noto'g'ri yoki bekor qilingan): %s — %s", provider, error[:200])
    conn.execute(
        "INSERT INTO provider_state (name, disabled_key, last_error, updated_at) VALUES (%s, %s, %s, now()) "
        "ON CONFLICT (name) DO UPDATE SET disabled_key = EXCLUDED.disabled_key, last_error = EXCLUDED.last_error, "
        "updated_at = now()", (provider, fingerprint, error[:200]))


def _recovered(conn, name: str) -> None:
    conn.execute("UPDATE provider_state SET fails = 0, cooldown_until = NULL, updated_at = now() "
                 "WHERE name = %s AND (fails > 0 OR cooldown_until IS NOT NULL)", (name,))


def _usage(conn, req: Request, target: Target | None, *, ok=True, error=None, cache_hit=False,
           tokens=(0, 0), latency_ms=None) -> None:
    cost = 0.0
    if target:
        cost = (tokens[0] * target.price_in + tokens[1] * target.price_out) / 1_000_000
    conn.execute(
        "INSERT INTO ai_usage (user_hash, target, profile, kind, input_tokens, output_tokens, cost_usd, cache_hit, ok, "
        "error, latency_ms) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (req.user_hash, target.id if target else None, req.profile, req.kind, tokens[0], tokens[1], cost, cache_hit, ok,
         error, latency_ms))


# --- kesh va limit ------------------------------------------------------------------------------------------------------

def _cached(conn, key: str) -> dict | None:
    return conn.execute(
        "UPDATE ai_cache SET hits = hits + 1 WHERE key_hash = %s AND (expires_at IS NULL OR expires_at > now()) "
        "RETURNING response, target", (key,)).fetchone()


def _store(conn, key: str, req: Request, target: Target, text: str) -> None:
    expires = _now() + timedelta(days=req.cache_ttl_days) if req.cache_ttl_days else None
    conn.execute(
        "INSERT INTO ai_cache (key_hash, kind, target, topic_id, response, expires_at) VALUES (%s, %s, %s, %s, %s, %s) "
        "ON CONFLICT (key_hash) DO UPDATE SET response = EXCLUDED.response, target = EXCLUDED.target, "
        "expires_at = EXCLUDED.expires_at, created_at = now()",
        (key, req.kind, target.id, req.topic_id, text, expires))


def used_today(conn, user_hash: str) -> int:
    """Kesh javoblari va xatolar hisobga kirmaydi."""
    day = _now().replace(hour=0, minute=0, second=0, microsecond=0)
    return conn.execute("SELECT count(*) AS n FROM ai_usage WHERE user_hash = %s AND created_at >= %s "
                        "AND ok AND NOT cache_hit", (user_hash, day)).fetchone()["n"]


def _valid(req: Request, text: str) -> bool:
    if not req.json_mode:
        return True
    try:
        data = json.loads(text)
    except ValueError:
        return False
    return isinstance(data, dict) and all(k in data for k in req.required_keys)


# --- asosiy -------------------------------------------------------------------------------------------------------------

def complete(conn, cfg: Config, req: Request, *, sleep=time.sleep, clock=time.monotonic) -> dict:
    """Butun javob bir martada. Busy / Unavailable / UserLimit — chaqiruvchiga."""
    gen = _run(conn, cfg, req, False, sleep, clock)
    while True:
        try:
            next(gen)
        except StopIteration as done:
            return done.value


def stream(conn, cfg: Config, req: Request, *, sleep=time.sleep, clock=time.monotonic):
    """Oqim: ("delta", matn) bo'laklari, bo'g'in oqim o'rtasida uzilsa ("reset", None) — keyingi bo'g'in boshidan yozadi;
    oxirida ("done", natija) (complete bilan bir xil lug'at). Keshdagi javob bitta bo'lak bo'lib keladi.
    json_mode bu yerda ishlatilmaydi (yarim JSON ko'rsatib bo'lmaydi)."""
    gen = _run(conn, cfg, req, True, sleep, clock)
    while True:
        try:
            yield next(gen)
        except StopIteration as done:
            yield "done", done.value
            return


def _call(cfg: Config, target: Target, req: Request, streaming: bool):
    """(bo'laklar iteratori, Completion | None). Oqimsiz chaqiruvda iterator bo'sh, natija tayyor."""
    provider = cfg.providers[target.provider]
    if not streaming:
        result = client.chat(provider.base_url, provider.api_key, target.model, req.messages,
                             max_tokens=req.max_tokens, temperature=req.temperature, json_mode=req.json_mode,
                             timeout=cfg.request_timeout, extra=target.extra)
        return iter(()), result
    return client.chat_stream(provider.base_url, provider.api_key, target.model, req.messages,
                              max_tokens=req.max_tokens, temperature=req.temperature,
                              timeout=cfg.request_timeout, extra=target.extra), None


def _run(conn, cfg: Config, req: Request, streaming: bool, sleep, clock):
    req.messages = privacy.scrub_messages(req.messages)
    key = cache_key(req) if req.cache else None
    if key:
        hit = _cached(conn, key)
        if hit:
            _usage(conn, req, None, cache_hit=True)
            if streaming:
                yield "delta", hit["response"]
            return {"text": hit["response"], "target": hit["target"], "cached": True}
    if req.user_hash and used_today(conn, req.user_hash) >= cfg.user_daily_limit:
        raise UserLimit()

    chain = [cfg.targets[i] for i in cfg.profiles[req.profile]]
    names = [t.id for t in chain] + sorted({t.provider for t in chain})
    deadline = clock() + cfg.queue_wait
    tried: set[str] = set()                 # bu so'rov uchun qaytib kelinmaydigan bo'g'inlar (400, buzuq javob, auth)
    while True:
        now = _now()
        states = _states(conn, names)
        waiting: list[float] = []           # band yoki chetlatilgan bo'g'inlar bo'shashiga qolgan soniyalar
        for target in chain:
            if target.id in tried:
                continue
            why = blocked(cfg, target, states, now)
            if why:
                if why[0] == "cooldown":
                    waiting.append((why[1] - now).total_seconds())
                continue
            if not _acquire(conn, target, now):
                waiting.append(60 - now.second)
                continue
            started, parts = clock(), []
            try:
                pieces, result = _call(cfg, target, req, streaming)
                for piece in pieces:
                    parts.append(piece)
                    yield "delta", piece
            except client.ProviderError as e:
                latency = int((clock() - started) * 1000)
                _usage(conn, req, target, ok=False, error=e.kind, latency_ms=latency)
                log.warning("AI %s: %s %s %s", target.id, e.kind, e.status or "", str(e)[:120])
                if parts:
                    yield "reset", None             # brauzer yozilganini o'chiradi, keyingi bo'g'in boshidan
                if e.kind in ("rate", "transient"):
                    _cooldown(conn, target.id, e.retry_after, f"{e.kind} {e.status or ''} {e}",
                              MAX_COOLDOWN if e.kind == "rate" else MAX_TRANSIENT_COOLDOWN)
                    waiting.append(e.retry_after if e.retry_after is not None else BASE_COOLDOWN)
                elif e.kind == "auth":
                    _disable(conn, target.provider, cfg.providers[target.provider].key_fingerprint, f"{e.status} {e}")
                    tried.update(t.id for t in chain if t.provider == target.provider)
                else:
                    tried.add(target.id)
                continue
            if result is None:                      # oqim: matn bo'laklardan, token soni taxminan (≈ 4 belgi)
                text = "".join(parts)
                result = client.Completion(text, sum(len(m["content"]) for m in req.messages
                                                     if isinstance(m.get("content"), str)) // 4, len(text) // 4, "stop")
            latency = int((clock() - started) * 1000)
            tokens = (result.input_tokens, result.output_tokens)
            if not _valid(req, result.text):
                _usage(conn, req, target, ok=False, error="invalid", tokens=tokens, latency_ms=latency)
                tried.add(target.id)
                continue
            _usage(conn, req, target, tokens=tokens, latency_ms=latency)
            _recovered(conn, target.id)
            if key:
                _store(conn, key, req, target, result.text)
            return {"text": result.text, "target": target.id, "cached": False,
                    "usage": {"input_tokens": tokens[0], "output_tokens": tokens[1], "latency_ms": latency}}

        if not waiting:
            raise Unavailable()
        pause = max(0.5, min(waiting))
        if clock() + pause > deadline:
            raise Busy(retry_after=max(1, int(min(waiting)) + 1))
        sleep(min(pause, 2.0))


def status(conn, cfg: Config) -> list[dict]:
    """/v1/holat uchun: har bir bo'g'in holati va bugungi hisob."""
    now = _now()
    names = list(cfg.targets) + list(cfg.providers)
    states = _states(conn, names)
    day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today = {r["target"]: r["n"] for r in conn.execute(
        "SELECT target, n FROM provider_counters WHERE win = 'd' AND bucket = %s", (day,))}
    errors = {r["name"]: r["last_error"] for r in conn.execute(
        "SELECT name, last_error FROM provider_state WHERE name = ANY(%s)", (names,))}
    out = []
    for t in cfg.targets.values():
        why = blocked(cfg, t, states, now)
        out.append({"id": t.id, "provider": t.provider, "model": t.model, "paid": t.paid,
                    "state": why[0] if why else "ok",
                    "until": why[1].isoformat() if why and why[1] else None,
                    "today": today.get(t.id, 0), "rpd": t.rpd, "rpm": t.rpm,
                    "last_error": errors.get(t.provider) if why and why[0] == "disabled" else errors.get(t.id)})
    return out

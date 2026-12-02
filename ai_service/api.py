"""HTTP API /v1. Faqat 127.0.0.1 da tinglaydi; har so'rovda X-Api-Key (asosiy sayt bilan umumiy maxfiy kalit)."""
import hmac
import logging

from flask import Flask, g, jsonify, request

from . import db, router, search
from .config import EMBED_MODEL, Config

ROLES = {"system", "user", "assistant"}
MAX_TEXT = 32_000              # barcha xabarlar matni, belgi
MAX_TOKENS = 4096


def _error(status: int, code: str, **extra):
    resp = jsonify({"error": code, **extra})
    resp.status_code = status
    if "retry_after" in extra:
        resp.headers["Retry-After"] = str(extra["retry_after"])
    return resp


def _messages(raw, profile: str) -> list[dict] | None:
    """Tekshirilgan xabarlar yoki None. Rasm qismlari (image_url) faqat vision profilida."""
    if not isinstance(raw, list) or not raw:
        return None
    out, size = [], 0
    for m in raw:
        if not isinstance(m, dict) or m.get("role") not in ROLES:
            return None
        content = m.get("content")
        if isinstance(content, str):
            size += len(content)
        elif isinstance(content, list) and profile == "vision":
            for part in content:
                if not isinstance(part, dict):
                    return None
                if part.get("type") == "text" and isinstance(part.get("text"), str):
                    size += len(part["text"])
                elif part.get("type") == "image_url" and isinstance(part.get("image_url"), dict):
                    continue
                else:
                    return None
        else:
            return None
        out.append({"role": m["role"], "content": content})
    return out if size <= MAX_TEXT else None


def create_app(cfg: Config) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024        # vision: rasm base64 ko'rinishida
    app.json.ensure_ascii = False
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    @app.before_request
    def _auth():
        given = request.headers.get("X-Api-Key", "")
        if not hmac.compare_digest(given.encode(), cfg.api_key.encode()):
            return _error(401, "unauthorized")

    def conn():
        if "conn" not in g:
            g.conn = db.connect(cfg.database_url)
        return g.conn

    @app.teardown_appcontext
    def _close(_exc):
        c = g.pop("conn", None)
        if c is not None:
            c.close()

    @app.get("/v1/holat")
    def holat():
        try:
            targets = router.status(conn(), cfg)
            usage = conn().execute(
                "SELECT count(*) FILTER (WHERE NOT cache_hit AND ok) AS calls, count(*) FILTER (WHERE cache_hit) AS cache_hits, "
                "count(*) FILTER (WHERE NOT ok) AS errors, coalesce(sum(cost_usd), 0)::float AS cost_usd "
                "FROM ai_usage WHERE created_at >= date_trunc('day', now() AT TIME ZONE 'UTC') AT TIME ZONE 'UTC'").fetchone()
        except Exception:
            app.logger.exception("holat: baza")
            return _error(503, "db_unavailable")
        profiles = {name: {"chain": chain, "ready": [t["id"] for t in targets if t["id"] in chain and t["state"] == "ok"]}
                    for name, chain in cfg.profiles.items()}
        return jsonify({"ok": all(p["ready"] for p in profiles.values()), "version": "v1",
                        "embedding_model": EMBED_MODEL, "allow_paid": cfg.allow_paid,
                        "user_daily_limit": cfg.user_daily_limit, "profiles": profiles, "targets": targets,
                        "today": usage})

    @app.post("/v1/qidiruv")
    def qidiruv():
        body = request.get_json(silent=True)
        query = body.get("sorov") if isinstance(body, dict) else None
        if not isinstance(query, str) or not 2 <= len(query.strip()) <= 2000:
            return _error(400, "bad_query")
        try:
            limit = min(20, max(1, int(body.get("limit", 8))))
        except (TypeError, ValueError):
            return _error(400, "bad_params")
        topic = str(body["mavzu"])[:10] if body.get("mavzu") else None
        return jsonify(search.search(conn(), cfg, query, limit=limit, topic=topic))

    @app.post("/v1/chat")
    def chat():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return _error(400, "json_required")
        profile = body.get("profile", "fast")
        if profile not in cfg.profiles:
            return _error(400, "unknown_profile")
        messages = _messages(body.get("messages"), profile)
        if messages is None:
            return _error(400, "bad_messages")
        try:
            req = router.Request(
                profile=profile, messages=messages, kind=str(body.get("kind", "chat"))[:30],
                user_hash=(str(body["user"])[:64] if body.get("user") else None),
                json_mode=bool(body.get("json")), required_keys=tuple(map(str, body.get("required_keys") or ())),
                cache=bool(body.get("cache", True)), cache_ttl_days=body.get("cache_ttl_days", 30),
                topic_id=(int(body["topic_id"]) if body.get("topic_id") is not None else None),
                prompt_version=str(body.get("prompt_version", ""))[:40],
                max_tokens=min(MAX_TOKENS, max(1, int(body.get("max_tokens", 1024)))),
                temperature=min(2.0, max(0.0, float(body.get("temperature", 0.3)))))
            if req.cache_ttl_days is not None:
                req.cache_ttl_days = float(req.cache_ttl_days)
        except (TypeError, ValueError):
            return _error(400, "bad_params")
        try:
            return jsonify(router.complete(conn(), cfg, req))
        except router.UserLimit:
            return _error(429, "user_limit", limit=cfg.user_daily_limit)
        except router.Busy as e:
            return _error(503, "busy", retry_after=e.retry_after)
        except router.Unavailable:
            return _error(502, "unavailable")

    return app

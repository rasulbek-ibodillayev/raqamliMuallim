"""HTTP API /v1. Faqat 127.0.0.1 da tinglaydi; har so'rovda X-Api-Key (asosiy sayt bilan umumiy maxfiy kalit)."""
import hmac
import logging

from flask import Flask, Response, g, jsonify, request

from . import db, router, search, solver, tutor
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
    app.config["MAX_CONTENT_LENGTH"] = 44 * 1024 * 1024       # vision rasm va attestatsiya fayli (≤ 30 MB) base64 da
    app.json.ensure_ascii = False
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    @app.before_request
    def _auth():
        if request.endpoint == "oqim":                 # brauzer: imzoli token bilan (kalitsiz)
            return None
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

    def _tutor(kind: str):
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return _error(400, "json_required")
        try:
            params = tutor.clean_params(kind, body)
        except tutor.BadParams as e:
            return _error(400, "bad_params", field=str(e))
        user = str(body["user"])[:64] if body.get("user") else None
        if body.get("oqim"):
            token = tutor.issue(conn(), cfg, kind, params, user)
            return jsonify({"token": token, "url": f"/v1/oqim/{token}", "expires_in": int(tutor.TOKEN_TTL.total_seconds())})
        try:
            return jsonify(tutor.answer(conn(), cfg, kind, params, user))
        except router.UserLimit:
            return _error(429, "user_limit", limit=cfg.user_daily_limit)
        except router.Busy as e:
            return _error(503, "busy", retry_after=e.retry_after)
        except router.Unavailable:
            return _error(502, "unavailable")

    @app.post("/v1/javob")
    def javob():
        """Foydalanuvchi savoliga javob (RAG + model). "oqim": true — token, aks holda tayyor bloklar."""
        return _tutor("javob")

    @app.post("/v1/tushuntirish")
    def tushuntirish():
        """Dars blokini n-usulda tushuntirish (hamma uchun bir marta keshlanadi)."""
        return _tutor("tushuntirish")

    @app.get("/v1/oqim/<token>")
    def oqim(token: str):
        c = db.connect(cfg.database_url)
        row = tutor.redeem(c, cfg, token[:100])
        if row is None:
            c.close()
            return _error(403, "bad_token")

        def generate():
            try:
                yield from tutor.sse(c, cfg, row)
            finally:
                c.close()
        # O'z ulanishi: g.conn so'rov tugashi bilan yopiladi, oqim esa undan keyin ham davom etadi
        return Response(generate(), mimetype="text/event-stream",
                        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    @app.get("/v1/konspekt/<code>")
    def konspekt(code: str):
        row = tutor.get_konspekt(conn(), code[:16])
        if row is None:
            return _error(404, "not_found")
        row["created_at"] = row["created_at"].isoformat()
        return jsonify(row)

    # ---------- Qoralamalar (ekspert paneli, 13e) ----------

    @app.get("/v1/qoralama/<code>")
    def qoralama(code: str):
        """Bosh mavzu: dars qoralamalari, mavzu konspekti, AI savollari soni."""
        from . import materials
        return jsonify(materials.drafts(conn(), code[:16]))

    @app.get("/v1/savollar")
    def savollar():
        """AI savollari: ?dan=<id> dan keyingilari (sahifa 200) yoki ?id=1,2,3 — shu savollarning hozirgi hukmi."""
        from . import materials
        ids = request.args.get("id")
        if ids is not None:
            try:
                nums = [int(x) for x in ids.split(",") if x][:500]
            except ValueError:
                return _error(400, "bad_request")
            return jsonify({"hukm": {str(k): v for k, v in materials.verdicts(conn(), nums).items()}})
        after = request.args.get("dan", 0, type=int) or 0
        limit = request.args.get("soni", materials.QUESTIONS_PAGE, type=int) or materials.QUESTIONS_PAGE
        return jsonify({"savollar": materials.questions_after(conn(), max(0, after), limit)})

    @app.post("/v1/tur-savollari")
    def tur_savollari():
        """Dars oqimi turi uchun yangi savollar (09.12, sayt fon vazifasi): {lesson_code, topic_code, dars, tur, kind,
        nazariya, namunalar, bor, soni} → {"savollar": [questions_after qatori]}. Bir necha o'n soniya davom etadi."""
        from . import materials
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or not body.get("lesson_code") or not body.get("tur"):
            return _error(400, "bad_request")
        try:
            return jsonify({"savollar": materials.write_type_questions(conn(), cfg, body)})
        except router.UserLimit:
            return _error(429, "user_limit", limit=cfg.user_daily_limit)
        except (router.Busy, solver.Stop):
            return _error(503, "busy")
        except router.Unavailable:
            return _error(502, "unavailable")

    @app.post("/v1/chizma")
    def chizma():
        """Ekspert tahrirlagan Mermaid matni → SVG (saytda chizma faqat tayyor SVG bilan ko'rinadi)."""
        from . import diagrams
        body = request.get_json(silent=True)
        code = body.get("code") if isinstance(body, dict) else None
        if not isinstance(code, str) or not code.strip() or len(code) > 10_000:
            return _error(400, "bad_request")
        try:
            return jsonify({"svg": diagrams.render(code)})
        except diagrams.RenderError as e:
            return _error(422, "render_error", xato=str(e))

    # --- 13e: eski savollar yechimlari ekspertizasi va yechish usullari (review.py) ---

    @app.get("/v1/yechimlar")
    def yechimlar():
        """Navbat: ?holat=kutmoqda|tasdiqlandi|rad&dan=<ustuvorlik>,<id>&dars=<kod>."""
        from . import review
        after = None
        if request.args.get("dan"):
            try:
                p, i = (int(x) for x in request.args["dan"].split(",", 1))
                after = (p, i)
            except ValueError:
                return _error(400, "bad_request")
        try:
            return jsonify(review.queue(conn(), request.args.get("holat", "kutmoqda"), after,
                                        lesson=(request.args.get("dars") or "")[:20] or None))
        except review.BadDecision:
            return _error(400, "bad_request")

    @app.post("/v1/yechimlar/<int:qid>")
    def yechim_qarori(qid: int):
        """Ekspert qarori: {holat, ekspert, kalit?, izoh?, usul?: {nom, matn}}."""
        from . import review
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return _error(400, "bad_request")
        try:
            return jsonify(review.decide(conn(), qid, body))
        except LookupError:
            return _error(404, "not_found")
        except review.BadDecision as e:
            return _error(400, "bad_request", maydon=str(e))

    @app.get("/v1/usullar")
    def usullar():
        """?darslar=1.2.1a.03,1.2.1a.04 → {dars: [{id, nom, bloklar}]}."""
        from . import review
        codes = [c[:20] for c in (request.args.get("darslar") or "").split(",") if c][:50]
        return jsonify({"usullar": review.methods(conn(), codes)})

    @app.post("/v1/usullar/<int:mid>/ochirish")
    def usul_ochirish(mid: int):
        from . import review
        return jsonify({"ochirildi": review.delete_method(conn(), mid)})

    @app.get("/v1/rasm/<digest>")
    def rasm(digest: str):
        """Savol rasmi (manbalar/_rasmlar, sha256 nomi) — ekspertizada savolni rasm bilan ko'rish uchun."""
        from . import review
        path = review.image_path(digest)
        if path is None:
            return _error(404, "not_found")
        return Response(path.read_bytes(), mimetype="image/png" if path.suffix == ".png" else "image/jpeg",
                        headers={"Cache-Control": "private, max-age=86400"})

    # --- yangi attestatsiya savollari (09.12, intake.py) ---

    @app.post("/v1/manbalar")
    def manba_yuklash():
        """{nom, sessiya: YYYY-MM, tur, base64} → {fayl}. Fayl manbalar/attestatsiya_savollari/ ga yoziladi."""
        import base64
        import binascii

        from . import intake
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return _error(400, "bad_request")
        try:
            data = base64.b64decode(str(body.get("base64") or ""), validate=True)
            return jsonify({"fayl": intake.save_upload(body.get("nom"), data, body.get("sessiya"), body.get("tur"))})
        except (binascii.Error, ValueError) as e:
            return _error(400, "bad_request", maydon=str(e))

    @app.post("/v1/manbalar/ishlash")
    def manba_ishlash():
        """{fayl} → ajratish, darsga bog'lash, yechish hisoboti. Uzoq (daqiqalar): sayt fon vazifasidan chaqiradi."""
        from . import intake
        body = request.get_json(silent=True)
        fname = body.get("fayl") if isinstance(body, dict) else None
        if not isinstance(fname, str) or not fname:
            return _error(400, "bad_request")
        try:
            return jsonify(intake.process(conn(), cfg, fname, solve=bool(body.get("yechish", True))))
        except LookupError:
            return _error(404, "not_found")
        except router.UserLimit:
            return _error(429, "user_limit", limit=cfg.user_daily_limit)
        except router.Busy:
            return _error(503, "busy")

    @app.get("/v1/attestatsiya")
    def attestatsiya():
        """?dan=<id> — yuklangan attestatsiya savollari (sahifa 200)."""
        from . import intake
        return jsonify({"savollar": intake.att_questions(conn(), max(0, request.args.get("dan", 0, type=int) or 0))})

    @app.get("/v1/dolzarblik")
    def dolzarblik():
        from . import intake
        return jsonify({"darslar": intake.relevance(conn())})

    @app.post("/v1/tur-qoralama")
    def tur_qoralama():
        """{dars, dars_nomi, mavjud_turlar, savollar} → {nom, tur, nazariya, usullar}."""
        from . import intake
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return _error(400, "bad_request")
        try:
            return jsonify(intake.type_draft(conn(), cfg, body))
        except ValueError as e:
            return _error(422, "bad_model_output", maydon=str(e))
        except router.UserLimit:
            return _error(429, "user_limit", limit=cfg.user_daily_limit)
        except router.Busy:
            return _error(503, "busy")
        except router.Unavailable:
            return _error(502, "unavailable")

    return app

import os

from app import create_app
from app.envfile import load_env

load_env()
if __name__ == "__main__":
    os.environ.setdefault("FLASK_DEBUG", "1")      # ishlab chiqish: SECRET_KEY shart emas, cookie http'da ham ishlaydi
    os.environ.setdefault("RM_WORKER", "1")        # fon vazifalari shu jarayonda (app/worker.py)
app = create_app()


def start_ai_service() -> None:
    """Ishlab chiqishda AI tutor ulanib tursin (20.12): AI_SERVICE_URL shu kompyuterda bo'lsa va xizmat javob bermasa —
    `python -m ai_service ishga` alohida jarayonda ishga tushadi, sayt to'xtaganda u ham to'xtaydi. Jurnal — %TEMP%\\
    raqamli-ai-xizmat.log. O'chirish: AI_AUTOSTART=0. Serverda AI xizmati alohida xizmat (16-bosqich)."""
    import atexit
    import socket
    import subprocess
    import sys
    import tempfile
    from urllib.parse import urlparse

    url = urlparse(os.environ.get("AI_SERVICE_URL") or "")
    if os.environ.get("AI_AUTOSTART") == "0" or url.hostname not in ("127.0.0.1", "localhost") or not url.port:
        return
    with socket.socket() as s:
        s.settimeout(0.5)
        if s.connect_ex(("127.0.0.1", url.port)) == 0:          # allaqachon ishlayapti
            return
    log = open(os.path.join(tempfile.gettempdir(), "raqamli-ai-xizmat.log"), "a", encoding="utf-8")
    proc = subprocess.Popen([sys.executable, "-m", "ai_service", "ishga"], cwd=os.path.dirname(os.path.abspath(__file__)),
                            env={**os.environ, "PYTHONIOENCODING": "utf-8"}, stdout=log, stderr=subprocess.STDOUT)
    atexit.register(proc.terminate)
    print(f" * AI xizmati ishga tushirildi (port {url.port}, jurnal: {log.name})")


if __name__ == "__main__":
    # Qayta yuklovchi (debug) ikkinchi jarayon ochadi — AI xizmati faqat asosiy jarayondan, bir marta
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        start_ai_service()
    # PORT muhit o'zgaruvchisi berilsa, o'sha portda ishlaydi (standart: 5000)
    app.run(debug=True, port=int(os.environ.get("PORT", 5000)))

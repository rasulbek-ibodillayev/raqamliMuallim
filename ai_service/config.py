"""Sozlamalar: ai_service/.env (asosiy saytdan alohida) va providers.json (provayderlar, modellar, profillar)."""
import hashlib
import json
import os
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Embedding — bitta qat'iy model, zaxiraga almashtirilmaydi. Almashtirilsa: SQL migratsiya (HALFVEC o'lchami)
# va hamma vektorlar qayta hisoblanadi
# 2026-12-02: Cloudflare bge-m3 (Gemini bepul limiti kuniga 1000 matn, indeksi bitta bo'lakka yopishgan; sql/004)
EMBED_PROVIDER = "cloudflare"
EMBED_MODEL = "@cf/baai/bge-m3"
EMBED_DIM = 1024


def load_env(path: Path = HERE / ".env") -> None:
    """KALIT=qiymat qatorlari; muhitda bor qiymat ustun turadi."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        key, sep, value = line.strip().partition("=")
        if sep and key.strip() and not key.startswith("#"):
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


@dataclass(frozen=True)
class Target:
    """Zanjirdagi bitta bo'g'in: provayder + model va uning limitlari."""
    id: str
    provider: str
    model: str
    family: str
    rpm: int | None = None             # daqiqalik limit (None — cheklanmagan)
    rpd: int | None = None             # kunlik limit (UTC kuni)
    paid: bool = False
    price_in: float = 0.0              # $ / 1 mln token
    price_out: float = 0.0
    vision: bool = False
    extra: dict | None = field(default=None, hash=False, compare=False)  # so'rov tanasiga qo'shimcha (masalan reasoning o'chirish)


@dataclass(frozen=True)
class Provider:
    name: str
    base_url: str
    key_env: str
    api_key: str | None
    free_suffix: str | None = None     # masalan OpenRouter ":free": bepul bo'lmagan model tasodifan pul yechmasin

    @property
    def key_fingerprint(self) -> str:
        """Kalit almashtirilganini bilish uchun (kalitning o'zi bazaga yozilmaydi)."""
        return hashlib.sha256((self.api_key or "").encode()).hexdigest()[:12]


@dataclass
class Config:
    database_url: str
    api_key: str
    providers: dict[str, Provider]
    targets: dict[str, Target]
    profiles: dict[str, list[str]]
    allow_paid: bool = False
    user_daily_limit: int = 20
    queue_wait: float = 20.0           # hamma provayder band bo'lsa shuncha soniya kutiladi
    request_timeout: float = 60.0
    port: int = 5100
    extra: dict = field(default_factory=dict)

    def usable(self, target: Target) -> str | None:
        """Ishlatib bo'lmasa sababi: no_key, paid; bo'lsa None."""
        if not self.providers[target.provider].api_key:
            return "no_key"
        if target.paid and not self.allow_paid:
            return "paid"
        return None


def _expand(url: str, env) -> str:
    """`{CLOUDFLARE_ACCOUNT_ID}` kabi o'rinlar muhitdan to'ldiriladi."""
    try:
        return url.format_map(env)
    except KeyError:
        return url


def load(env: dict | None = None, providers_file: Path = HERE / "providers.json") -> Config:
    env = os.environ if env is None else env
    raw = json.loads(providers_file.read_text(encoding="utf-8"))
    providers = {name: Provider(name, _expand(p["base_url"], env), p["key_env"], env.get(p["key_env"]) or None,
                                p.get("free_suffix"))
                 for name, p in raw["providers"].items()}
    targets = {}
    for t in raw["models"]:
        if t["provider"] not in providers:
            raise ValueError(f"providers.json: {t['id']} — noma'lum provayder {t['provider']}")
        target = Target(**{k: v for k, v in t.items() if not k.startswith("_")})
        suffix = providers[target.provider].free_suffix
        if suffix and not target.paid and not target.model.endswith(suffix):
            raise ValueError(f"providers.json: {target.id} — bepul model nomi {suffix} bilan tugashi kerak (yoki paid=true)")
        targets[target.id] = target
    profiles = raw["profiles"]
    for name, chain in profiles.items():
        missing = [i for i in chain if i not in targets]
        if missing:
            raise ValueError(f"providers.json: «{name}» profilida noma'lum model: {missing}")
    api_key = env.get("AI_API_KEY", "")
    if len(api_key) < 32:
        raise RuntimeError("AI_API_KEY berilmagan yoki qisqa (kamida 32 belgi). ai_service/.env ga yozing (.env.example)")
    return Config(
        database_url=env.get("AI_DATABASE_URL", "postgresql://raqamli:raqamli@localhost:5432/raqamli_ai"),
        api_key=api_key, providers=providers, targets=targets, profiles=profiles,
        allow_paid=env.get("AI_ALLOW_PAID") == "1",
        user_daily_limit=int(env.get("AI_USER_DAILY_LIMIT", 20)),
        queue_wait=float(env.get("AI_QUEUE_WAIT", 20)),
        request_timeout=float(env.get("AI_REQUEST_TIMEOUT", 60)),
        port=int(env.get("AI_PORT", 5100)),
    )

"""OpenAI formatidagi yengil mijoz: standart urllib (openai paketi +45 MB RAM, httpx +15 MB — 2-bo'lim).

Hamma provayderlar bir xil `POST {base_url}/chat/completions` va `GET {base_url}/models` ni qo'llaydi.
"""
import json
import re
import socket
import urllib.error
import urllib.request
from collections.abc import Iterator
from dataclasses import dataclass

USER_AGENT = "raqamli-ai/1"


class ProviderError(Exception):
    """kind: rate (429), transient (5xx, timeout, tarmoq), auth (401/403), bad (boshqa 4xx), invalid (buzuq javob)."""

    def __init__(self, kind: str, message: str, status: int | None = None, retry_after: float | None = None):
        super().__init__(message)
        self.kind, self.status, self.retry_after = kind, status, retry_after


@dataclass
class Completion:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    finish_reason: str | None = None


# Ba'zi modellar (Gemma 4) fikrlash qismini javob matni ichida <thought>…</thought> bilan beradi — foydalanuvchiga
# ko'rsatilmaydi va keshga yozilmaydi.
_THOUGHT = re.compile(r"<(thought|think)>.*?</\1>\s*", re.S)
_OPEN = re.compile(r"<(thought|think)>", re.S)
_TAGS = ("<thought>", "<think>")
_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$")


def strip_thoughts(text: str, partial: bool = False) -> str:
    """Yopilgan fikrlash bloklari olib tashlanadi. partial=True (oqim): yopilmagan blok va oxiridagi chala teg
    (masalan «<tho») ham hozircha ko'rsatilmaydi."""
    text = _THOUGHT.sub("", text)
    m = _OPEN.search(text)
    if m:                                   # yopilmagan blok (javob uzilgan yoki hali yozilyapti)
        return text[:m.start()]
    if not partial:
        return text
    for tag in _TAGS:
        for k in range(len(tag) - 1, 0, -1):
            if text.endswith(tag[:k]):
                return text[:-k]
    return text


def _retry_after(headers) -> float | None:
    value = headers.get("Retry-After") if headers else None
    try:
        return max(0.0, float(value)) if value is not None else None
    except ValueError:
        return None          # HTTP-sana ko'rinishi — standart chetlatish ishlatiladi


def _open(method: str, url: str, api_key: str, body: dict | None, timeout: float):
    data = json.dumps(body, ensure_ascii=False).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {api_key}", "Content-Type": "application/json", "User-Agent": USER_AGENT})
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        detail = e.read()[:300].decode("utf-8", "replace") if e.fp else ""
        if e.code == 429 and "too large" in detail.lower():
            # Groq: so'rov modelning daqiqalik token limitidan katta — kutish yordam bermaydi, keyingi bo'g'in
            raise ProviderError("bad", detail, e.code) from None
        if e.code == 429:
            raise ProviderError("rate", detail, e.code, _retry_after(e.headers)) from None
        if e.code in (401, 403):
            raise ProviderError("auth", detail, e.code) from None
        if e.code >= 500 or e.code == 408:
            raise ProviderError("transient", detail, e.code, _retry_after(e.headers)) from None
        raise ProviderError("bad", detail, e.code) from None
    except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError) as e:
        raise ProviderError("transient", str(e)) from None


def _request(method: str, url: str, api_key: str, body: dict | None, timeout: float) -> dict:
    resp = _open(method, url, api_key, body, timeout)
    try:
        with resp:
            raw = resp.read()
    except (socket.timeout, TimeoutError, ConnectionError, OSError) as e:
        raise ProviderError("transient", str(e)) from None
    try:
        return json.loads(raw)
    except ValueError:
        raise ProviderError("invalid", "JSON emas") from None


def chat(base_url: str, api_key: str, model: str, messages: list[dict], *, max_tokens: int = 1024,
         temperature: float = 0.3, json_mode: bool = False, timeout: float = 60.0,
         extra: dict | None = None) -> Completion:
    body = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature,
            **(extra or {})}
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    data = _request("POST", base_url.rstrip("/") + "/chat/completions", api_key, body, timeout)
    choices = data.get("choices") if isinstance(data, dict) else None
    choice = choices[0] if isinstance(choices, list) and choices and isinstance(choices[0], dict) else {}
    text = (choice.get("message") or {}).get("content")
    if isinstance(text, str):
        text = strip_thoughts(text)
        if json_mode:                       # ba'zi modellar JSON'ni ```json … ``` ichida beradi
            text = _FENCE.sub("", text.strip())
    if not isinstance(text, str) or not text.strip():
        # Masalan Gemini «content_filter: RECITATION» — darslik matnini so'zma-so'z qaytarishni rad etadi
        raise ProviderError("invalid", f"bo'sh javob ({choice.get('finish_reason') or 'sababsiz'})")
    usage = data.get("usage") or {}
    return Completion(text, int(usage.get("prompt_tokens") or 0), int(usage.get("completion_tokens") or 0),
                      choice.get("finish_reason"))


def chat_stream(base_url: str, api_key: str, model: str, messages: list[dict], *, max_tokens: int = 1024,
                temperature: float = 0.3, timeout: float = 60.0, extra: dict | None = None) -> Iterator[str]:
    """Oqim (`stream: true`, SSE): matn bo'laklarini qaytaradi. Ulanish xatosi — birinchi bo'lakdan oldin ProviderError;
    oqim o'rtasida uzilsa ham ProviderError (router chaqiruvchiga «qaytadan» signalini beradi).
    Token sarfi oqimda har provayderda turlicha keladi, shuning uchun so'ralmaydi (router taxminan hisoblaydi)."""
    body = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature, "stream": True,
            **(extra or {})}
    resp = _open("POST", base_url.rstrip("/") + "/chat/completions", api_key, body, timeout)
    got, raw_text, shown = False, "", 0
    try:
        with resp:
            for raw in resp:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                try:
                    chunk = json.loads(data)
                except ValueError:
                    continue
                choices = chunk.get("choices") if isinstance(chunk, dict) else None
                delta = (choices[0].get("delta") or {}).get("content") if choices and isinstance(choices[0], dict) else None
                if isinstance(delta, (int, float)) and not isinstance(delta, bool):
                    delta = str(delta)              # Cloudflare son tokenini JSON son qilib yuboradi: "content": 10
                if isinstance(delta, str) and delta:
                    raw_text += delta
                    visible = strip_thoughts(raw_text, partial=True)
                    if len(visible) > shown:
                        got = True
                        yield visible[shown:]
                        shown = len(visible)
    except (socket.timeout, TimeoutError, ConnectionError, OSError) as e:
        raise ProviderError("transient", f"oqim uzildi: {e}") from None
    if not got:
        raise ProviderError("invalid", "bo'sh oqim")


def list_models(base_url: str, api_key: str, timeout: float = 20.0) -> set[str]:
    data = _request("GET", base_url.rstrip("/") + "/models", api_key, None, timeout)
    items = data.get("data") or data.get("result") or []
    # Gemini ba'zan "models/gemini-..." ko'rinishida qaytaradi
    return {str(m.get("id") or m.get("name", "")).removeprefix("models/") for m in items if isinstance(m, dict)}


def embed(base_url: str, api_key: str, model: str, inputs: list[str], *, dimensions: int, timeout: float = 60.0,
          send_dimensions: bool = True) -> list[list[float]]:
    """send_dimensions=False — model o'lchamini o'zi belgilaydi (o'lcham baribir tekshiriladi)."""
    body = {"model": model, "input": inputs} | ({"dimensions": dimensions} if send_dimensions else {})
    data = _request("POST", base_url.rstrip("/") + "/embeddings", api_key, body, timeout)
    try:
        items = sorted(data["data"], key=lambda d: d.get("index", 0))
        vectors = [d["embedding"] for d in items]
    except (KeyError, TypeError):
        raise ProviderError("invalid", "data[].embedding yo'q") from None
    if len(vectors) != len(inputs) or any(len(v) != dimensions for v in vectors):
        raise ProviderError("invalid", "embedding soni yoki o'lchami mos emas")
    return vectors

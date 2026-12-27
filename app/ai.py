"""AI fallback; fastest provider first."""
import logging, os, time
import httpx

log = logging.getLogger("ai")
CLIENT = httpx.Client(timeout=httpx.Timeout(40, connect=5))
down: dict[str, float] = {}
URLS = {"groq": "https://api.groq.com/openai/v1/chat/completions",
        "openrouter": "https://openrouter.ai/api/v1/chat/completions"}

def call(name: str, prompt: str, client: httpx.Client) -> str:
    key, model = os.environ[f"{name.upper()}_API_KEY"], os.environ[f"{name.upper()}_MODEL"]
    if name == "gemini":
        r = client.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                        headers={"x-goog-api-key": key},
                        json={"contents": [{"parts": [{"text": prompt}]}]})
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    r = client.post(URLS[name], headers={"Authorization": f"Bearer {key}"},
                    json={"model": model, "messages": [{"role": "user", "content": prompt}]})
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]

def generate(prompt: str, client=None, sleep=time.sleep) -> tuple[str, str]:
    order = os.getenv("AI_PRIORITY", "groq,gemini,openrouter").split(",")
    names = [n for n in map(str.strip, order) if os.getenv(f"{n.upper()}_API_KEY") and os.getenv(f"{n.upper()}_MODEL")]
    # skip recently failed providers, unless that leaves none
    for name in [n for n in names if down.get(n, 0) <= time.monotonic()] or names:
        for attempt in range(2):
            try:
                return call(name, prompt, client or CLIENT), name
            except (httpx.HTTPError, KeyError, IndexError, ValueError) as e:
                code = getattr(getattr(e, "response", None), "status_code", None)
                log.warning("%s failed (%s %s)", name, type(e).__name__, code)
                if not code or code < 500 or attempt:
                    break
                sleep(1)
        down[name] = time.monotonic() + 60
    raise RuntimeError("No AI provider available")

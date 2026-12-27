"""Gemini -> Groq -> OpenRouter with retries and fallback."""
import logging, os, time
import httpx

log = logging.getLogger("ai")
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

def generate(prompt: str, client=None, retries=2, sleep=time.sleep) -> tuple[str, str]:
    client = client or httpx.Client(timeout=45)
    order = os.getenv("AI_PRIORITY", "gemini,groq,openrouter").split(",")
    for name in (n.strip() for n in order):
        if not (os.getenv(f"{name.upper()}_API_KEY") and os.getenv(f"{name.upper()}_MODEL")):
            continue
        for attempt in range(retries):
            try:
                return call(name, prompt, client), name
            except (httpx.HTTPError, KeyError, IndexError, ValueError) as e:
                code = getattr(getattr(e, "response", None), "status_code", None)
                log.warning("%s failed (%s %s)", name, type(e).__name__, code)
                if code and code < 500 and code != 429:
                    break  # retrying will not help
                if attempt + 1 < retries:
                    sleep(2 ** attempt)
    raise RuntimeError("No AI provider available")

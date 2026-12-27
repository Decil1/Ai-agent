import os
os.environ.update(DATABASE_URL="sqlite:///./test.db", API_TOKEN="t" * 32)
import httpx
from fastapi.testclient import TestClient
from app import ai, jobs
from app.main import DEFAULT, app, check

def test_fallback(monkeypatch):
    for n in ("GEMINI", "GROQ"):
        monkeypatch.setenv(n + "_API_KEY", "k")
        monkeypatch.setenv(n + "_MODEL", "m")
    def handler(req):
        if "google" in req.url.host:
            return httpx.Response(429)
        return httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}]})
    client = httpx.Client(transport=httpx.MockTransport(handler))
    assert ai.generate("x", client, sleep=lambda _: None) == ("ok", "groq")

def test_scoring():
    p = {**DEFAULT, "skills": ["Excel"]}
    j = {"title": "HR Analyst", "location": "Mumbai", "description": "Excel and SQL. 0-1 years experience."}
    m = jobs.score(j, p)
    assert m["score"] == 85 and m["missing_skills"] == ["SQL"]
    assert jobs.score({**j, "title": "Senior HR Analyst"}, p)["score"] < 60

def test_fabrication_flags():
    assert len(check("SQL expert, 5 years", "Excel", ["SQL", "Excel"])) == 2

def test_auth():
    c = TestClient(app)
    assert c.get("/jobs").status_code in (401, 403)
    assert c.get("/jobs", headers={"Authorization": "Bearer " + "t" * 32}).status_code == 200

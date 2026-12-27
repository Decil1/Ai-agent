"""Discovery via public Greenhouse/Lever board APIs, plus explainable scoring."""
import html, re
import httpx

def clean(s: str) -> str:
    return re.sub(r"<[^>]+>", " ", html.unescape(s or "")).strip()

def fetch(source: str, board: str, client: httpx.Client) -> list[dict]:
    if source == "greenhouse":
        r = client.get(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs", params={"content": "true"})
        r.raise_for_status()
        return [{"company": board, "title": j["title"], "location": (j.get("location") or {}).get("name", ""),
                 "url": j["absolute_url"], "description": clean(j.get("content"))} for j in r.json()["jobs"]]
    r = client.get(f"https://api.lever.co/v0/postings/{board}", params={"mode": "json"})
    r.raise_for_status()
    return [{"company": board, "title": j["text"], "location": j.get("categories", {}).get("location", ""),
             "url": j["hostedUrl"], "description": "\n".join(
                 [j.get("descriptionPlain", "")] + [clean(x.get("content")) for x in j.get("lists", [])])}
            for j in r.json()]

def words(s: str) -> set:
    return set(re.findall(r"[a-z]+", s.lower()))

def has(skill: str, text: str) -> bool:
    return bool(re.search(rf"(?<!\w){re.escape(skill.lower())}(?!\w)", text.lower()))

def score(job: dict, p: dict) -> dict:
    title, desc = words(job["title"]), job["description"]
    role = any(words(r) <= title for r in p["roles"])
    asked = [s for s in p["skill_vocabulary"] if has(s, desc)]
    matched = [s for s in asked if s.lower() in {x.lower() for x in p["skills"]}]
    loc = any(has(c, job["location"]) for c in p["locations"])
    years = [int(y) for y in re.findall(r"(\d+)\s*(?:\+|-\s*\d+|to\s+\d+)?\s*years?[^.\n]{0,40}experience", desc, re.I)]
    senior = bool(title & {"senior", "sr", "lead", "manager", "head", "director", "principal"})
    exp_ok = not senior and (not years or min(years) <= p["max_experience_years"])
    skill_pts = round(30 * len(matched) / len(asked)) if asked else 0
    total = 40 * role + skill_pts + 15 * loc + 15 * exp_ok
    if not exp_ok:
        total = min(total, 59)
    return {"score": total, "role_match": role, "location_match": loc, "experience_ok": exp_ok,
            "matched_skills": matched, "missing_skills": [s for s in asked if s not in matched],
            "salary": "Not extracted; check the listing"}

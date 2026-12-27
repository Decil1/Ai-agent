# AI Job Application Agent

Finds entry-level jobs on Greenhouse and Lever boards, scores them, drafts application documents and tracks them. You submit each application yourself.

## Easy start
Double-click `start.bat`. The dashboard opens in your browser. Add your AI keys and model names to `.env`, then restart.

## Run (Windows PowerShell, Python 3.12)
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(32))"   # put this in API_TOKEN in .env
notepad .env
pytest -q
uvicorn app.main:app --env-file .env
```
Open http://127.0.0.1:8000/docs and click **Authorize** with your token.

1. `PATCH /profile`: `{"skills":["Excel","Power BI"],"boards":["greenhouse:SLUG","lever:SLUG"]}`. The slug is the company name in its careers-page URL.
2. `POST /resume`, then `POST /discover`, then `GET /jobs`.
3. `POST /jobs/{id}/prepare`. Read the draft and warnings, apply at `apply_at`, then set the status to `Submitted`.

Add at least one AI key and its current model name. For OpenRouter, pick a free model or set a spending limit.

## Deploy
1. Create a Postgres database (Neon or Supabase).
2. Create a Render web service from this repo (Docker) and add the `.env.example` variables.
3. Add GitHub secrets `APP_URL` and `API_TOKEN` for the 6-hourly search.

Free tiers can sleep or hit quotas, and GitHub may delay scheduled runs. Check each provider's data terms before uploading your resume.

## Limits
- The minimum salary of ₹30,000 per month is not filtered automatically. Check each listing.
- LinkedIn, Indeed and Naukri are not searched.
- Warnings catch only unsupported numbers and listed skills. Proofread every draft.

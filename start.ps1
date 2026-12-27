$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (!(Test-Path .venv)) { py -3 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -q -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
$t = (Select-String -Path .env -Pattern '^API_TOKEN=(.*)$').Matches[0].Groups[1].Value.Trim().Trim('"')
if ($t.Length -lt 24) {
  $t = [guid]::NewGuid().ToString('N')
  (Get-Content .env) -replace '^API_TOKEN=.*$', "API_TOKEN=$t" | Set-Content .env
}
Start-Process powershell -WindowStyle Hidden -ArgumentList "-NoProfile -Command Start-Sleep 4; Start-Process 'http://127.0.0.1:8000/#token=$t'"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --env-file .env

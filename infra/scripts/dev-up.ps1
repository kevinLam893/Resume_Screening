Write-Host "Starting Postgres (pgvector)..."
Set-Location (Join-Path $PSScriptRoot "..\docker")
docker compose up -d

Write-Host "Done. Next:"
Write-Host "  cd backend/api-server"
Write-Host "  python -m venv .venv && .\.venv\Scripts\activate"
Write-Host "  pip install -r requirements.txt"
Write-Host "  alembic upgrade head"
Write-Host "  uvicorn app.main:app --reload --port 8000"
Write-Host "  cd apps/admin-web && npm install && npm run dev"

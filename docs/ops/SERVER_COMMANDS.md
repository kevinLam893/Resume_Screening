# 运维命令

## Docker Postgres

```bash
cd infra/docker
docker compose up -d
docker compose logs -f postgres
docker compose down
```

## 后端

```bash
cd backend/api-server
# Windows
.venv\Scripts\activate
alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 前端

```bash
cd apps/admin-web
npm run dev
npm run build
```

## 健康检查

```bash
curl http://localhost:8000/api/v1/health
```

# 运维命令

## Docker Postgres（可选本地）

```bash
cd infra/docker
docker compose up -d
docker compose logs -f postgres
docker compose down
```

当前联调也可使用远程库（需已安装 pgvector）。远程检查参考：`infra/scripts/check_pgvector_remote.sh`（SSH 环境自备）。

## 后端

```bash
cd backend/api-server
# Windows
.venv\Scripts\activate
# 确保已配置 .env（DATABASE_URL / LLM_* / EMBEDDING_*）
alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## 前端

```bash
cd apps/admin-web
npm install
npm run dev
npm run build
```

Vite 开发代理：`/api` → `http://127.0.0.1:8000`。

## 健康检查

```bash
curl http://127.0.0.1:8000/api/v1/health
```

# API 契约

Base：`/api/v1`  
鉴权：`Authorization: Bearer <jwt>`（除 login / health）

## 统一响应

```json
{
  "code": 0,
  "message": "ok",
  "traceId": "uuid",
  "data": {}
}
```

业务错误：`code != 0`，HTTP 可为 400/401/403/404/409/500。

分页：`page` 从 1 开始，`pageSize` 默认 20。

## 主要端点

| Method | Path | 说明 | 角色 |
|---|---|---|---|
| GET | `/health` | 健康检查 | 公开 |
| POST | `/auth/login` | 登录，返回 token + user | 公开 |
| GET | `/auth/me` | 当前用户 | hr/admin |
| GET | `/resumes` | 列表筛选分页 | hr/admin |
| GET | `/resumes/{id}` | 详情 | hr/admin |
| PATCH | `/resumes/{id}` | 更新备注/标签/归档 | hr/admin |
| DELETE | `/resumes/{id}` | 删除 | hr/admin |
| POST | `/resumes/{id}/reindex` | 重新解析向量化 | hr/admin |
| POST | `/ingest/upload` | 上传文件入库 | hr/admin |
| POST | `/ingest/url` | URL 抓取入库 | hr/admin |
| POST | `/ingest/email/sync` | 触发邮箱同步 | admin |
| GET | `/ingest/jobs` | 入库任务列表 | hr/admin |
| GET | `/ingest/jobs/{id}` | 任务详情 | hr/admin |
| GET | `/chat/sessions` | 会话列表 | hr/admin |
| POST | `/chat/sessions` | 新建会话 | hr/admin |
| GET | `/chat/sessions/{id}/messages` | 消息历史 | hr/admin |
| POST | `/chat/sessions/{id}/messages` | 发送自然语言查询 | hr/admin |
| GET | `/admin/users` | 用户列表 | admin |
| POST | `/admin/users` | 创建用户 | admin |

## 登录请求

```json
{ "username": "admin", "password": "******" }
```

## 对话查询请求

```json
{ "content": "找5年以上Java后端简历" }
```

响应 `data` 为 assistant 消息，主要字段：

- `content`：摘要说明
- `criteria`：条件回显（`yearsMin` / `skills` / `education` / `keywords` / `semanticQuery`）
- `followUps`：追问 chips（`label` / `text`）
- `matches[]`：`resumeId`、`name`、`yearsExperience`、`skills`、`score`、`rank`、`reason`、`hits`、`misses`、`highlights`

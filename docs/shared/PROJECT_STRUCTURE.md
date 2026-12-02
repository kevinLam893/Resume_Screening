# 专案目录结构

```text
Resume_Screening/
├── README.md
├── AGENTS.md
├── PROJECT_MASTER.md
├── apps/
│   └── admin-web/
├── backend/
│   └── api-server/
├── infra/
│   ├── docker/
│   └── scripts/
├── docs/
│   ├── product/
│   ├── shared/
│   ├── backend/
│   ├── web/
│   ├── ai/
│   ├── security/
│   ├── development/
│   ├── ops/
│   └── governance/
└── .gitignore
```

## Backend 包结构

```text
backend/api-server/
├── app/
│   ├── main.py
│   ├── core/           # config, security, response
│   ├── db/             # session, base
│   ├── models/
│   ├── schemas/
│   ├── api/v1/         # routers
│   ├── services/       # business
│   ├── adapters/       # llm, embedding, collectors
│   └── workers/        # email poller hooks
├── alembic/
├── tests/
├── requirements.txt
└── .env.example
```

## Admin Web

```text
apps/admin-web/src/
├── api/
├── assets/
├── components/
├── layouts/
├── router/
├── stores/
├── views/
│   ├── login/
│   ├── resumes/
│   ├── ingest/
│   ├── chat/
│   └── system/
├── types/
└── utils/
```

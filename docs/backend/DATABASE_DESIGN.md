# 数据库设计

PostgreSQL + 扩展 `vector`（pgvector）。

## users

| 列 | 类型 | 说明 |
|---|---|---|
| id | bigserial PK | |
| username | varchar(64) unique | |
| password_hash | varchar(255) | bcrypt |
| role | varchar(16) | admin / hr |
| is_active | boolean | 默认 true |
| created_at / updated_at | timestamptz | |

## resumes

| 列 | 类型 | 说明 |
|---|---|---|
| id | bigserial PK | |
| name | varchar(128) | 可空 |
| email / phone | varchar | 可空 |
| years_experience | numeric(4,1) | 可空 |
| skills | jsonb | 字符串数组 |
| education | text | 可空 |
| summary | text | 可空 |
| raw_text | text | 解析全文 |
| source | varchar(16) | upload / url / email |
| source_url | text | |
| email_message_id | varchar(255) | 幂等 |
| original_filename | varchar(512) | |
| storage_path | text | 相对存储路径 |
| status | varchar(16) | pending/parsing/indexed/failed/archived |
| tags | jsonb | |
| notes | text | |
| parse_error | text | |
| created_by | bigint FK users | |
| created_at / updated_at | timestamptz | |

## resume_chunks

| 列 | 类型 | 说明 |
|---|---|---|
| id | bigserial PK | |
| resume_id | bigint FK | cascade |
| chunk_index | int | |
| content | text | |
| embedding | vector(1024) | DEC-016；默认 BAAI/bge-m3 |
| created_at | timestamptz | |

索引：`resume_id`；向量可用 IVFFlat / HNSW（数据量大后再建）。

## ingest_jobs

| 列 | 类型 | 说明 |
|---|---|---|
| id | bigserial PK | |
| source | varchar(16) | upload/url/email |
| status | varchar(16) | pending/running/success/failed |
| resume_id | bigint nullable | |
| payload | jsonb | URL、文件名等 |
| error_message | text | |
| logs | text | |
| created_by | bigint | |
| created_at / updated_at | timestamptz | |

## chat_sessions / chat_messages

会话归属 `user_id`；消息含 `role`（user/assistant/system）、`content`、`matches` jsonb。

## system_settings

非密钥键值；密钥仅环境变量。

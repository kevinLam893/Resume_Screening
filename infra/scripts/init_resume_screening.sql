-- Resume Screening schema init (matches Alembic 0001 + 0002)
-- Run while connected to database: resumescreening
-- CREATE EXTENSION may require a superuser (postgres).

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(64) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(16) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS system_settings (
    id BIGSERIAL PRIMARY KEY,
    key VARCHAR(128) NOT NULL UNIQUE,
    value TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS resumes (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(128),
    email VARCHAR(255),
    phone VARCHAR(64),
    years_experience NUMERIC(4, 1),
    skills JSONB,
    education TEXT,
    summary TEXT,
    raw_text TEXT,
    source VARCHAR(16) NOT NULL,
    source_url TEXT,
    email_message_id VARCHAR(255),
    original_filename VARCHAR(512),
    storage_path TEXT,
    status VARCHAR(16) NOT NULL DEFAULT 'pending',
    tags JSONB,
    notes TEXT,
    parse_error TEXT,
    created_by BIGINT REFERENCES users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS resume_chunks (
    id BIGSERIAL PRIMARY KEY,
    resume_id BIGINT NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    embedding vector(1024),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_resume_chunks_resume_id ON resume_chunks (resume_id);

CREATE TABLE IF NOT EXISTS ingest_jobs (
    id BIGSERIAL PRIMARY KEY,
    source VARCHAR(16) NOT NULL,
    status VARCHAR(16) NOT NULL DEFAULT 'pending',
    resume_id BIGINT REFERENCES resumes(id),
    payload JSONB,
    error_message TEXT,
    logs TEXT,
    created_by BIGINT REFERENCES users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS chat_sessions (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id),
    title VARCHAR(255) NOT NULL DEFAULT '新会话',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS chat_messages (
    id BIGSERIAL PRIMARY KEY,
    session_id BIGINT NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
    role VARCHAR(16) NOT NULL,
    content TEXT NOT NULL,
    matches JSONB,
    criteria JSONB,
    follow_ups JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS alembic_version (
    version_num VARCHAR(32) NOT NULL PRIMARY KEY
);
INSERT INTO alembic_version (version_num)
VALUES ('0002_chat_criteria_followups')
ON CONFLICT (version_num) DO NOTHING;

-- Login: admin / admin123
INSERT INTO users (username, password_hash, role, is_active)
VALUES (
    'admin',
    '$2b$12$aqOmH2liHWkDNpV9ua0LCu.NfGSZ9hEixZNnOS.C/3A/5RXETXSkm',
    'admin',
    TRUE
)
ON CONFLICT (username) DO NOTHING;

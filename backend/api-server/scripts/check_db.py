from sqlalchemy import create_engine, text

from app.core.config import get_settings


def main() -> None:
    s = get_settings()
    print("dim", s.embedding_dimensions)
    print("llm_model", s.llm_model)
    print("emb_model", s.embedding_model)
    print("key_set", bool(s.llm_api_key) and not s.llm_api_key.startswith("sk-你"))
    eng = create_engine(s.database_url, pool_pre_ping=True, connect_args={"connect_timeout": 15})
    with eng.connect() as c:
        c.execute(text("SELECT 1"))
        try:
            c.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            c.commit()
            print("pgvector_ready", True)
        except Exception as exc:
            print("pgvector_ready", False, str(exc))
        tables = c.execute(
            text("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename")
        ).fetchall()
        print("tables", [r[0] for r in tables])


if __name__ == "__main__":
    main()

from sqlalchemy import text
from app.db.connection import engine


def main() -> None:
    with engine.connect() as db:
        print("database:", db.execute(text("SELECT current_database()")).scalar_one())
        print("pgvector:", db.execute(text("SELECT extversion FROM pg_extension WHERE extname = 'vector'")).scalar_one_or_none() or "missing; run migrations/setup")
        print("rag documents:", db.execute(text("SELECT count(*) FROM rag.documents")).scalar_one())


if __name__ == "__main__":
    main()

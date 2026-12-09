"""Personal-schema PostgreSQL backend for RAG ingest and retrieval (RAG_DB_BACKEND=postgres).

Uses the same DB_* variables and the same account/schema guard as api/crud.py, so a student's personal DB role
and DB_SCHEMA are the only things this module can touch. No service_role key, no Supabase REST client.
Default behaviour of the repository is unchanged: nothing here runs unless RAG_DB_BACKEND=postgres.
"""
from __future__ import annotations

import os

TABLE = "poc_chunks"
MATCH_FN = "poc_match_chunks"
MAX_TOP_K = 10


def enabled() -> bool:
    return (os.getenv("RAG_DB_BACKEND") or "").strip().lower() == "postgres"


def vector_literal(vec) -> str:
    return "[" + ",".join(repr(float(x)) for x in vec) + "]"


def connect():
    import psycopg
    conn = psycopg.connect(host=os.environ["DB_HOST"], port=int(os.environ["DB_PORT"]), dbname=os.environ["DB_NAME"],
                           user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"],
                           sslmode=os.environ["DB_SSLMODE"], connect_timeout=10)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT current_user, current_schema()")
            db_user, db_schema = cur.fetchone()
        if db_user != os.environ["DB_USER"].split(".")[0]:
            raise PermissionError("DB account mismatch")
        if db_schema != os.environ["DB_SCHEMA"]:
            raise PermissionError("DB schema mismatch")
        return conn
    except Exception:
        conn.close()
        raise


def store_rows(rows: list[dict]) -> None:
    """Upsert chunk rows (id, source, page, content, embedding) into <DB_SCHEMA>.poc_chunks; one transaction."""
    from psycopg import sql
    table = sql.Identifier(os.environ["DB_SCHEMA"], TABLE)
    query = sql.SQL("""
        INSERT INTO {} (id, source, page, content, embedding)
        VALUES (%s, %s, %s, %s, %s::extensions.vector)
        ON CONFLICT (id) DO UPDATE SET source = EXCLUDED.source, page = EXCLUDED.page,
            content = EXCLUDED.content, embedding = EXCLUDED.embedding
    """).format(table)
    params = [(r["id"], r["source"], r["page"], r["content"], vector_literal(r["embedding"])) for r in rows]
    with connect() as conn:
        with conn.cursor() as cur:
            cur.executemany(query, params)
        conn.commit()


def match(vector, top_k: int = 4) -> list[dict]:
    """Top-K candidates from <DB_SCHEMA>.poc_match_chunks; same keys as the REST RPC (id, source, page, content, similarity)."""
    from psycopg import sql
    fn = sql.Identifier(os.environ["DB_SCHEMA"], MATCH_FN)
    query = sql.SQL("SELECT id, source, page, content, similarity FROM {}(%s::extensions.vector, %s)").format(fn)
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (vector_literal(vector), max(1, min(int(top_k), MAX_TOP_K))))
            cols = [d.name for d in cur.description]
            return [dict(zip(cols, row)) for row in cur.fetchall()]

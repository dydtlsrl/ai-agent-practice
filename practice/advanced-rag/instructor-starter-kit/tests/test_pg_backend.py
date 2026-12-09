"""RAG_DB_BACKEND=postgres: personal-schema psycopg backend, tested with a fake connection (no DB, no network)."""
import os
import unittest
from unittest import mock

from scripts import pg_backend


class FakeCursor:
    def __init__(self, log, rows=None):
        self.log, self._rows = log, rows or []
        self.description = [mock.Mock(name=n) for n in ()]

    def __enter__(self): return self
    def __exit__(self, *a): return False

    def executemany(self, query, params): self.log.append(("many", list(params)))

    def execute(self, query, params=None):
        self.log.append(("exec", params))
        self.description = []
        for n in ("id", "source", "page", "content", "similarity"):
            m = mock.Mock(); m.name = n; self.description.append(m)

    def fetchall(self): return self._rows


class FakeConn:
    def __init__(self, log, rows=None): self.log, self.rows, self.committed = log, rows, False
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def cursor(self): return FakeCursor(self.log, self.rows)
    def commit(self): self.committed = True


ENV = {"DB_SCHEMA": "ax2_test"}


class PgBackendTests(unittest.TestCase):
    def test_disabled_by_default(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("RAG_DB_BACKEND", None)
            self.assertFalse(pg_backend.enabled())

    def test_enabled_only_for_postgres(self):
        for value, expected in (("postgres", True), (" Postgres ", True), ("supabase", False), ("", False)):
            with mock.patch.dict(os.environ, {"RAG_DB_BACKEND": value}):
                self.assertEqual(pg_backend.enabled(), expected)

    def test_vector_literal(self):
        self.assertEqual(pg_backend.vector_literal([1, 0.5, 0]), "[1.0,0.5,0.0]")

    def test_store_rows_upserts_and_commits(self):
        log = []
        conn = FakeConn(log)
        rows = [{"id": "h:1:0", "source": "a.pdf", "page": 1, "content": "text", "embedding": [0.1, 0.2]}]
        with mock.patch.dict(os.environ, ENV), mock.patch.object(pg_backend, "connect", return_value=conn):
            pg_backend.store_rows(rows)
        self.assertTrue(conn.committed)
        self.assertEqual(log[0], ("many", [("h:1:0", "a.pdf", 1, "text", "[0.1,0.2]")]))

    def test_match_returns_dicts_and_clamps_top_k(self):
        log = []
        conn = FakeConn(log, rows=[("id1", "a.pdf", 2, "body", 0.9)])
        with mock.patch.dict(os.environ, ENV), mock.patch.object(pg_backend, "connect", return_value=conn):
            out = pg_backend.match([0.0, 1.0], top_k=99)
        self.assertEqual(out, [{"id": "id1", "source": "a.pdf", "page": 2, "content": "body", "similarity": 0.9}])
        self.assertEqual(log[0], ("exec", ("[0.0,1.0]", pg_backend.MAX_TOP_K)))


if __name__ == "__main__":
    unittest.main()

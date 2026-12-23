import sqlite3
import tempfile
import unittest
from pathlib import Path
from schema_snapshot import inspect_schema, snapshot, demo

class SnapshotTests(unittest.TestCase):
    def test_demo_tables(self):
        self.assertEqual([t["name"] for t in demo()["tables"]], ["batches", "widgets"])

    def test_metadata_and_no_values(self):
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE a(id INTEGER PRIMARY KEY, label TEXT DEFAULT 'synthetic-default')")
            db.execute("INSERT INTO a VALUES(1,'synthetic-row')")
            data = inspect_schema(db)
        self.assertEqual(data["tables"][0]["columns"][0]["primary_key_position"], 1)
        self.assertNotIn("synthetic-default", str(data))
        self.assertNotIn("synthetic-row", str(data))

    def test_quote_in_table_name(self):
        with sqlite3.connect(":memory:") as db:
            db.execute('CREATE TABLE "odd table"(name TEXT)')
            self.assertEqual(inspect_schema(db)["tables"][0]["name"], "odd table")

    def test_indexes_and_internal_exclusion(self):
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE a(id INTEGER PRIMARY KEY AUTOINCREMENT, n INTEGER UNIQUE)")
            tables = inspect_schema(db)["tables"]
            self.assertEqual(len(tables), 1)
            self.assertTrue(tables[0]["indexes"][0]["unique"])

    def test_existing_read_only(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "a?b.sqlite"
            with sqlite3.connect(path) as db:
                db.execute("CREATE TABLE demo(x INTEGER)")
            before = path.read_bytes()
            self.assertEqual(snapshot(path)["tables"][0]["name"], "demo")
            self.assertEqual(path.read_bytes(), before)

    def test_missing_file_not_created(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "missing.sqlite"
            with self.assertRaises(sqlite3.Error):
                snapshot(path)
            self.assertFalse(path.exists())

if __name__ == "__main__":
    unittest.main()

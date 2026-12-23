"""Summarize SQLite schema metadata without selecting user table rows."""
import argparse
import json
from pathlib import Path
import sqlite3


def inspect_schema(connection):
    """Produce ordered table/column/index metadata; exclude defaults, DDL and row data."""
    tables = []
    query = """SELECT name FROM sqlite_schema
               WHERE type='table' AND substr(name,1,7) != 'sqlite_'
               ORDER BY name"""
    for (name,) in connection.execute(query):
        columns = [
            {"name": column, "type": kind, "not_null": bool(required),
             "primary_key_position": pk, "hidden": hidden}
            for column, kind, required, pk, hidden
            in connection.execute(
                'SELECT name,type,"notnull",pk,hidden FROM pragma_table_xinfo(?) ORDER BY cid',
                (name,))
        ]
        indexes = [
            {"name": idx_name, "unique": bool(unique), "origin": origin,
             "partial": bool(partial)}
            for idx_name, unique, origin, partial in connection.execute(
                'SELECT name,"unique",origin,partial FROM pragma_index_list(?) ORDER BY name',
                (name,))
        ]
        tables.append({"name": name, "columns": columns, "indexes": indexes})
    return {"tables": tables}


def snapshot(path):
    """Open an existing local file with SQLite mode=ro and query_only."""
    uri = Path(path).resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    try:
        connection.execute("PRAGMA query_only=ON")
        return inspect_schema(connection)
    finally:
        connection.close()


def demo():
    with sqlite3.connect(":memory:") as conn:
        conn.executescript("""CREATE TABLE widgets(id INTEGER PRIMARY KEY, label TEXT UNIQUE);
                            CREATE TABLE batches(id INTEGER PRIMARY KEY, quantity INTEGER NOT NULL);""")
        return inspect_schema(conn)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--db", type=Path)
    group.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    try:
        result = demo() if args.demo else snapshot(args.db)
    except (sqlite3.Error, OSError, ValueError) as exc:
        parser.exit(2, f"snapshot failed: {type(exc).__name__}\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

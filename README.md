# SQLite schema snapshot

Before a migration, it helps to compare columns and index metadata with a known snapshot without exporting customer rows. This CLI inspects only local SQLite schema metadata and emits deterministic JSON for review.

## Run it

Python 3.10+ and SQLite 3.26+; standard library only. The demo builds a synthetic in-memory database:

```sh
python schema_snapshot.py --demo
```

The result includes these table and column values (selected fields):

| Table | Column | Type | NOT NULL | PK position |
|---|---|---|---|---:|
| batches | id | INTEGER | false | 1 |
| batches | quantity | INTEGER | true | 0 |
| widgets | id | INTEGER | false | 1 |
| widgets | label | TEXT | false | 0 |

To inspect an existing database and save its metadata:

```sh
python schema_snapshot.py --db /path/to/test.sqlite > schema.json
```

File mode uses SQLite `mode=ro` and `query_only`. The output includes ordered table and column metadata, hidden flags and index names/unique/origin/partial flags, but excludes user table rows, default expressions, raw DDL, internal SQLite tables and views. Schema identifiers may still reveal private information. This is neither a full DDL reconstruction nor a migration utility.

```sh
python -m unittest -v
```

MIT.

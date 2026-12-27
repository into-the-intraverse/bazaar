"""Notes storage. SQLite with FTS5 enabled."""
import sqlite_utils

db = sqlite_utils.Database("notes.db")
if "notes" not in db.table_names():
    db["notes"].create({"id": int, "author": str, "body": str, "created": str}, pk="id")
    db["notes"].enable_fts(["body"], create_triggers=True)

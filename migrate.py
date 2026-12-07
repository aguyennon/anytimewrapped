import shutil
import sqlite3
from pathlib import Path

from db import OWNER, SHARED, db_path, get_connection, init_db

OLD = Path("anytimewrapped.db")  # the single database the app used until now
NEW = db_path(OWNER)

if not OLD.exists():
    print(f"{OLD} not found. Run this from the project folder.")
elif NEW.exists():
    print(f"{NEW} already exists, so nothing was copied.")
else:
    NEW.parent.mkdir(exist_ok=True)
    shutil.copy2(OLD, NEW)  # a copy, not a move: the old file stays as a backup
    init_db(OWNER)  # makes sure the plays table exists

    # cover links are shared by every user now, so copy them into the shared file
    with get_connection(SHARED) as shared:
        shared.execute("CREATE TABLE IF NOT EXISTS covers (track_id TEXT PRIMARY KEY, url TEXT)")
        old = sqlite3.connect(OLD)
        try:
            rows = old.execute("SELECT track_id, url FROM covers").fetchall()
        except sqlite3.OperationalError:
            rows = []  # the old file never had a covers table
        old.close()
        shared.executemany("INSERT OR IGNORE INTO covers (track_id, url) VALUES (?, ?)", rows)

    with get_connection(OWNER) as conn:
        plays = conn.execute("SELECT COUNT(*) FROM plays").fetchone()[0]
    print(f"Copied {plays:,} plays to {NEW} and {len(rows):,} covers to {db_path(SHARED)}.")
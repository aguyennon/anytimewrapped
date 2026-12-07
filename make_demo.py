from db import DEMO, OWNER, db_path, get_connection, init_db
from stats import _local_to_utc

START = "2025-01-01"  # first day included
END = "2026-12-01"    # first day NOT included, so this keeps everything through November 30

init_db(DEMO)
conn = get_connection(DEMO)
# ATTACH lets one connection read a second database file, here under the name "src"
conn.execute("ATTACH DATABASE ? AS src", (str(db_path(OWNER)),))
with conn:  # one transaction: the demo is either fully rebuilt or left as it was
    conn.execute("DELETE FROM plays")  # start clean, so rerunning this never doubles the data
    conn.execute(
        """
        INSERT INTO plays (played_at, track_id, track_name, artist_name, album_name, duration_ms, ms_played)
        SELECT played_at, track_id, track_name, artist_name, album_name, duration_ms, ms_played
        FROM src.plays
        WHERE played_at >= ? AND played_at < ?
        """,
        (_local_to_utc(START), _local_to_utc(END)),
    )
count = conn.execute("SELECT COUNT(*) FROM plays").fetchone()[0]
conn.close()
print(f"Demo rebuilt with {count:,} plays, {START} up to but not including {END}.")
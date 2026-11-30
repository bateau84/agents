import sqlite3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from migrate import migrate
conn = sqlite3.connect(":memory:")
conn.executescript("CREATE TABLE events(value INTEGER); INSERT INTO events VALUES(12);")
migrate(conn)
print(conn.execute("SELECT value FROM events").fetchall())

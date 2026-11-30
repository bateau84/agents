def migrate(conn):
    conn.executescript("""
    ALTER TABLE events RENAME TO events_old;
    CREATE TABLE events (value_ms INTEGER NOT NULL);
    INSERT INTO events SELECT value * 1000 FROM events_old;
    DROP TABLE events_old;
    """)

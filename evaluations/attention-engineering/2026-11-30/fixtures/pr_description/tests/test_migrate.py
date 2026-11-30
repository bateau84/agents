import sqlite3
import unittest
from migrate import migrate

class MigrationTests(unittest.TestCase):
    def test_new_reader(self):
        conn = sqlite3.connect(":memory:")
        conn.executescript("CREATE TABLE events(value INTEGER); INSERT INTO events VALUES(12);")
        migrate(conn)
        self.assertEqual(conn.execute("SELECT value_ms FROM events").fetchall(), [(12000,)])

import sqlite3
import os
from datetime import datetime, timezone


class LocalDB:
    def __init__(self, db_path=None):
        try:
            if db_path is None:
                db_path = os.path.join(
                    os.path.dirname(__file__),
                    "exits.db"
                )

            self.conn = sqlite3.connect(
                db_path,
                check_same_thread=False
            )

            self._create_table()
            self._migrate()

        except Exception as e:
            print(f"[DB ERROR] Failed to initialize DB: {e}")
            raise

    def _create_table(self):
        try:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS exits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    person_id INTEGER,
                    timestamp TEXT NOT NULL,
                    snapshot_path TEXT,
                    synced INTEGER DEFAULT 0
                )
            """)
            self.conn.commit()

        except Exception as e:
            print(f"[DB ERROR] Failed to create table: {e}")

    def _migrate(self):
        """
        Safe schema migration (runs once)
        """
        try:
            cur = self.conn.execute("PRAGMA table_info(exits)")
            columns = [row[1] for row in cur.fetchall()]

            if "snapshot_path" not in columns:
                self.conn.execute(
                    "ALTER TABLE exits ADD COLUMN snapshot_path TEXT"
                )
                self.conn.commit()
                print("[DB] Migrated exits table (added snapshot_path)")

        except Exception as e:
            print(f"[DB ERROR] Migration failed: {e}")

    def log_exit(self, person_id, snapshot_path=None):
        try:
            ts = datetime.now(timezone.utc).isoformat()

            self.conn.execute(
                """
                INSERT INTO exits (person_id, timestamp, snapshot_path)
                VALUES (?, ?, ?)
                """,
                (person_id, ts, snapshot_path)
            )

            self.conn.commit()
            print(f"[DB] Logged exit person={person_id}")

        except Exception as e:
            print(f"[DB ERROR] Failed to log exit: {e}")

    def get_unsynced(self):
        try:
            cur = self.conn.execute(
                """
                SELECT id, person_id, timestamp, snapshot_path
                FROM exits
                WHERE synced = 0
                """
            )
            return cur.fetchall()

        except Exception as e:
            print(f"[DB ERROR] Failed to fetch unsynced exits: {e}")
            return []

    def mark_synced(self, exit_id):
        try:
            self.conn.execute(
                "UPDATE exits SET synced = 1 WHERE id = ?",
                (exit_id,)
            )
            self.conn.commit()

        except Exception as e:
            print(f"[DB ERROR] Failed to mark synced: {e}")

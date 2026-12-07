import sqlite3
from pathlib import Path
from contextlib import closing

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "help_desk.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def get_connection(db_path=DB_PATH):
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(db_path=DB_PATH):
    with closing(get_connection(db_path)) as connection:
        with connection:
            connection.executescript(
                SCHEMA_PATH.read_text(encoding="utf-8")
            )


def seed_data(db_path=DB_PATH):
    with closing(get_connection(db_path)) as connection:
        with connection:
            connection.executemany(
                """
                INSERT OR IGNORE INTO employees
                (id, name, email, department)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (1, "John Smith", "john@example.com", "Finance"),
                    (2, "Anna Brown", "anna@example.com", "HR")
                ]
            )

            connection.executemany(
                """
                INSERT OR IGNORE INTO support_engineers
                (id, name, email, specialization)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (1, "Michael Wilson", "michael@example.com", "Hardware"),
                    (2, "David Miller", "david@example.com", "Software")
                ]
            )

            connection.executemany(
                """
                INSERT OR IGNORE INTO categories
                (id, name, description)
                VALUES (?, ?, ?)
                """,
                [
                    (1, "Hardware", "Computer hardware problems"),
                    (2, "Software", "Software and application problems"),
                    (3, "Network", "Network and internet problems")
                ]
            )


if __name__ == "__main__":
    init_db()
    seed_data()
    print(f"Database initialized: {DB_PATH}")

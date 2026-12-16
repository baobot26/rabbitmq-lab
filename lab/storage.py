import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path


@contextmanager
def database(name):
    directory = Path(os.environ.get("LAB_DATA_DIR", ".lab-data"))
    directory.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(directory / f"{name}.sqlite3")) as connection:
        with connection:
            yield connection


def record_course(db, event):
    db.execute("""
        CREATE TABLE IF NOT EXISTS enrollment (
            student_id TEXT NOT NULL,
            course_id TEXT NOT NULL,
            PRIMARY KEY (student_id, course_id)
        )
    """)
    db.execute(
        "INSERT INTO enrollment VALUES (?, ?) ON CONFLICT DO NOTHING",
        (event.student_id, event.course_id),
    )

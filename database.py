from contextlib import contextmanager
import os
from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = Path(os.environ.get("DATABASE_PATH", str(BASE_DIR / "tasks.db")))


def connect_db():
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = None
    return connection


@contextmanager
def db_connection():
    connection = connect_db()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def create_table():
    with db_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task TEXT NOT NULL,
                completed INTEGER DEFAULT 0,
                due_date TEXT,
                priority TEXT DEFAULT 'Medium',
                category TEXT DEFAULT 'Other'
            )
        """)
        columns = {
            column[1] for column in cursor.execute("PRAGMA table_info(tasks)")
        }
        if "completed" not in columns:
            cursor.execute("ALTER TABLE tasks ADD COLUMN completed INTEGER DEFAULT 0")
        if "due_date" not in columns:
            cursor.execute("ALTER TABLE tasks ADD COLUMN due_date TEXT")
        if "priority" not in columns:
            cursor.execute("ALTER TABLE tasks ADD COLUMN priority TEXT DEFAULT 'Medium'")
        if "category" not in columns:
            cursor.execute("ALTER TABLE tasks ADD COLUMN category TEXT DEFAULT 'Other'")


def add_task(task, due_date, priority, category):
    with db_connection() as connection:
        connection.execute(
            "INSERT INTO tasks (task, due_date, priority, category) VALUES (?, ?, ?, ?)",
            (task, due_date or None, priority, category)
        )


def get_tasks():
    with db_connection() as connection:
        return connection.execute(
            "SELECT * FROM tasks ORDER BY id DESC"
        ).fetchall()


def update_task(task_id, new_task, priority, category, due_date=None, update_due_date=False):
    with db_connection() as connection:
        if update_due_date:
            connection.execute(
                """UPDATE tasks
                   SET task = ?, priority = ?, category = ?, due_date = ?
                   WHERE id = ?""",
                (new_task, priority, category, due_date or None, task_id)
            )
        else:
            connection.execute(
                """UPDATE tasks
                   SET task = ?, priority = ?, category = ?
                   WHERE id = ?""",
                (new_task, priority, category, task_id)
            )


def delete_task(task_id):
    with db_connection() as connection:
        connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))


def mark_task_completed(task_id):
    with db_connection() as connection:
        connection.execute(
            "UPDATE tasks SET completed = 1 WHERE id = ?", (task_id,)
        )


def mark_task_pending(task_id):
    with db_connection() as connection:
        connection.execute(
            "UPDATE tasks SET completed = 0 WHERE id = ?", (task_id,)
        )


def task_exists(task_id):
    with db_connection() as connection:
        return connection.execute(
            "SELECT 1 FROM tasks WHERE id = ?", (task_id,)
        ).fetchone() is not None


def search_tasks(keyword):
    with db_connection() as connection:
        return connection.execute(
            "SELECT * FROM tasks WHERE task LIKE ? ORDER BY id DESC",
            ("%" + keyword + "%",)
        ).fetchall()

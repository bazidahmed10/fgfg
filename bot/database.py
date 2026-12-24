import sqlite3
from bot.config import DB_PATH

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS materials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL,
                title TEXT NOT NULL,
                body TEXT,
                file_id TEXT,
                file_name TEXT,
                added_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

def save_user(user):
    with connect() as conn:
        conn.execute("""
            INSERT INTO users(user_id, username, first_name)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                username=excluded.username,
                first_name=excluded.first_name
        """, (user.id, user.username or "", user.first_name or ""))

def add_material(kind, title, body=None, file_id=None, file_name=None, added_by=None):
    with connect() as conn:
        cur = conn.execute("""
            INSERT INTO materials(kind, title, body, file_id, file_name, added_by)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (kind, title, body, file_id, file_name, added_by))
        return cur.lastrowid

def list_materials(kind, limit=8, offset=0):
    with connect() as conn:
        return conn.execute("""
            SELECT * FROM materials WHERE kind=?
            ORDER BY id DESC LIMIT ? OFFSET ?
        """, (kind, limit, offset)).fetchall()

def get_material(material_id):
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM materials WHERE id=?", (material_id,)
        ).fetchone()

def count_users():
    with connect() as conn:
        return conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]

def count_materials():
    with connect() as conn:
        return conn.execute("SELECT COUNT(*) FROM materials").fetchone()[0]

def all_user_ids():
    with connect() as conn:
        return [r[0] for r in conn.execute("SELECT user_id FROM users").fetchall()]

import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent / "data" / "content_agent.db"
DB.parent.mkdir(exist_ok=True)

def connect():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            platform TEXT NOT NULL,
            content_type TEXT NOT NULL,
            caption TEXT NOT NULL,
            hashtags TEXT,
            description TEXT,
            video_script TEXT,
            scene_suggestions TEXT,
            scheduled_at TEXT NOT NULL,
            media_path TEXT,
            status TEXT NOT NULL DEFAULT 'scheduled',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            published_at TEXT,
            publish_note TEXT
        )
        """)

def save_post(**data):
    fields = ["topic", "platform", "content_type", "caption", "hashtags", "description",
              "video_script", "scene_suggestions", "scheduled_at", "media_path"]
    values = [data.get(field, "") for field in fields]
    with connect() as conn:
        cur = conn.execute(
            f"INSERT INTO posts ({','.join(fields)}) VALUES ({','.join(['?']*len(fields))})",
            values
        )
        return cur.lastrowid

def list_posts():
    with connect() as conn:
        return conn.execute("SELECT * FROM posts ORDER BY id DESC").fetchall()

def get_due_posts(now_iso):
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM posts WHERE status='scheduled' AND scheduled_at<=? ORDER BY scheduled_at",
            (now_iso,)
        ).fetchall()

def get_post(post_id):
    with connect() as conn:
        return conn.execute("SELECT * FROM posts WHERE id=?", (post_id,)).fetchone()

def set_post_status(post_id, status, note="", published_at=None):
    with connect() as conn:
        conn.execute(
            "UPDATE posts SET status=?, publish_note=?, published_at=? WHERE id=?",
            (status, note, published_at, post_id)
        )

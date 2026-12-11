"""SQLite connection and schema management for EcoGreen."""

import os
import sqlite3

from flask import current_app, g


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL COLLATE NOCASE UNIQUE,
    password_hash TEXT NOT NULL,
    eco_points INTEGER NOT NULL DEFAULT 0 CHECK (eco_points >= 0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    author_name TEXT NOT NULL,
    message TEXT NOT NULL CHECK (length(message) BETWEEN 1 AND 280),
    category TEXT NOT NULL,
    photo_path TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    initial_likes INTEGER NOT NULL DEFAULT 0 CHECK (initial_likes >= 0),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS likes (
    post_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (post_id, user_id),
    FOREIGN KEY (post_id) REFERENCES posts (id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    body TEXT NOT NULL CHECK (length(body) BETWEEN 1 AND 500),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (post_id) REFERENCES posts (id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    rating INTEGER CHECK (rating BETWEEN 1 AND 5),
    message TEXT NOT NULL DEFAULT '',
    is_public INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_posts_created_at ON posts (created_at);
CREATE INDEX IF NOT EXISTS idx_comments_post_id ON comments (post_id, created_at);
CREATE INDEX IF NOT EXISTS idx_feedback_user_id ON feedback (user_id);
"""


DEMO_POSTS = [
    (
        "Felix Kihiu",
        "I planted a tree during Mazingira day in THE ALLIANCE HIGH SCHOOL.",
        "Tree Planting",
        1,
    ),
    (
        "David Mwangi",
        "Switched our dorm to LED bulbs and cut evening power use by a third.",
        "Energy Saving",
        17,
    ),
    (
        "Brian Otieno",
        "Planted 12 indigenous seedlings behind the science block — our Miyawaki micro-forest is taking root! 🌱",
        "Tree Planting",
        34,
    ),
    (
        "Wangui Kamau",
        "Led a clean-up at the school gate and took 8 kg of plastic to the county recycling point.",
        "Waste Reduction",
        21,
    ),
]


def get_db():
    """Return the current request's SQLite connection."""
    if "db" not in g:
        database_path = current_app.config["DATABASE"]
        os.makedirs(os.path.dirname(os.path.abspath(database_path)), exist_ok=True)
        g.db = sqlite3.connect(database_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.execute("PRAGMA busy_timeout = 5000")
    return g.db


def close_db(_error=None):
    """Close the request's SQLite connection, if one was opened."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    """Create tables and seed the original sample Community posts once."""
    database_path = app.config["DATABASE"]
    os.makedirs(os.path.dirname(os.path.abspath(database_path)), exist_ok=True)

    db = sqlite3.connect(database_path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)

    post_count = db.execute("SELECT COUNT(*) FROM posts").fetchone()[0]
    if post_count == 0:
        db.executemany(
            """
            INSERT INTO posts (author_name, message, category, initial_likes)
            VALUES (?, ?, ?, ?)
            """,
            DEMO_POSTS,
        )

    db.commit()
    db.close()

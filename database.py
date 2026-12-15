import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "orbit.db"


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            organiser TEXT NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT,
            start_time TEXT,
            end_time TEXT,
            venue TEXT,
            country TEXT DEFAULT 'SG',
            category TEXT DEFAULT 'ncs',
            format TEXT NOT NULL,
            topic TEXT,
            fee TEXT NOT NULL,
            description TEXT NOT NULL,
            badge TEXT,
            banner TEXT,
            registration_url TEXT,
            contact TEXT,
            visit_count INTEGER NOT NULL DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS external_event_tracking (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL CHECK (category IN ('local', 'global')),
            registration_url TEXT NOT NULL,
            visit_count INTEGER NOT NULL DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(title, category, registration_url)
        )
    """)

    conn.commit()
    conn.close()

def create_event(event):
    conn = get_db_connection()

    try:
        cursor = conn.execute("""
            INSERT INTO events (
                title,
                organiser,
                start_date,
                end_date,
                start_time,
                end_time,
                venue,
                country,
                category,
                format,
                topic,
                fee,
                description,
                badge,
                banner,
                registration_url,
                contact
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            event["title"],
            event["organiser"],
            event["start_date"],
            event.get("end_date"),
            event.get("start_time"),
            event.get("end_time"),
            event.get("venue"),
            "SG",
            "ncs",
            event["format"],
            event.get("topic"),
            event["fee"],
            event["description"],
            event.get("badge"),
            event.get("banner"),
            event.get("registration_url"),
            event.get("contact")
        ))

        conn.commit()
        return cursor.lastrowid

    finally:
        conn.close()

def get_events():
    conn = get_db_connection()

    try:
        rows = conn.execute("""
            SELECT * FROM events
            WHERE category = 'ncs'
            ORDER BY start_date ASC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()   

def track_event_visit(event_id):
    conn = get_db_connection()

    try:
        event = conn.execute("""
            SELECT registration_url
            FROM events
            WHERE id = ?
        """, (event_id,)).fetchone()

        if not event or not event["registration_url"]:
            return None

        conn.execute("""
            UPDATE events
            SET visit_count = visit_count + 1
            WHERE id = ?
        """, (event_id,))

        conn.commit()

        return event["registration_url"]

    finally:
        conn.close() 


def register_external_event(title, category, registration_url):
    conn = get_db_connection()

    try:
        conn.execute("""
            INSERT INTO external_event_tracking (
                title,
                category,
                registration_url
            ) VALUES (?, ?, ?)
            ON CONFLICT(title, category, registration_url)
            DO NOTHING
        """, (title, category, registration_url))

        event = conn.execute("""
            SELECT id, visit_count
            FROM external_event_tracking
            WHERE title = ?
            AND category = ?
            AND registration_url = ?
        """, (title, category, registration_url)).fetchone()

        conn.commit()

        return dict(event)

    finally:
        conn.close()


def track_external_event_visit(event_id):
    conn = get_db_connection()

    try:
        event = conn.execute("""
            SELECT registration_url
            FROM external_event_tracking
            WHERE id = ?
        """, (event_id,)).fetchone()

        if not event:
            return None

        conn.execute("""
            UPDATE external_event_tracking
            SET visit_count = visit_count + 1
            WHERE id = ?
        """, (event_id,))

        conn.commit()

        return event["registration_url"]

    finally:
        conn.close()

def get_external_events():
    conn = get_db_connection()

    try:
        rows = conn.execute("""
            SELECT *
            FROM external_event_tracking
            ORDER BY visit_count DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")


    
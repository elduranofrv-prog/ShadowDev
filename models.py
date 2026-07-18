"""
SQLite database layer for the SMS Reminder System.

Handles table creation, CRUD operations for reminders,
and timezone-aware datetime storage (stored as ISO-8601 UTC strings).
"""

import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone

from config import DB_PATH


def get_connection() -> sqlite3.Connection:
    """Create a new SQLite connection with row-factory enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


@contextmanager
def get_db():
    """Context manager that yields a connection and commits/rolls back."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Create the reminders table if it doesn't exist."""
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id            TEXT PRIMARY KEY,
                name          TEXT NOT NULL,
                phone         TEXT NOT NULL,
                reminder_text TEXT NOT NULL,
                scheduled_at  TEXT NOT NULL,   -- ISO-8601 UTC datetime
                created_at    TEXT NOT NULL,   -- ISO-8601 UTC datetime
                sent          INTEGER NOT NULL DEFAULT 0,
                sent_at       TEXT             -- ISO-8601 UTC datetime when actually sent
            )
        """)
        # Index for fast lookup of unsent reminders
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_reminders_pending
            ON reminders (sent, scheduled_at)
        """)
        # Index for phone-based queries
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_reminders_phone
            ON reminders (phone)
        """)


# ---------------------------------------------------------------------------
# CRUD operations
# ---------------------------------------------------------------------------

def create_reminder(name: str, phone: str, reminder_text: str,
                    scheduled_at: datetime) -> dict:
    """
    Insert a new reminder and return it as a dict.

    Args:
        name:          User's display name.
        phone:         Phone number in international format (e.g. +254712345678).
        reminder_text: The SMS body to send.
        scheduled_at:  Timezone-aware datetime when the SMS should fire.

    Returns:
        dict with the new reminder's fields.
    """
    reminder_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    # Normalise scheduled_at to UTC ISO string
    scheduled_utc = scheduled_at.astimezone(timezone.utc).isoformat()

    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO reminders (id, name, phone, reminder_text, scheduled_at, created_at, sent)
            VALUES (?, ?, ?, ?, ?, ?, 0)
            """,
            (reminder_id, name, phone, reminder_text, scheduled_utc, now),
        )

    return {
        "id": reminder_id,
        "name": name,
        "phone": phone,
        "reminder_text": reminder_text,
        "scheduled_at": scheduled_utc,
        "created_at": now,
        "sent": False,
        "sent_at": None,
    }


def get_reminders_by_phone(phone: str, upcoming_only: bool = True) -> list[dict]:
    """
    Fetch reminders for a given phone number.

    Args:
        phone:         The phone number to look up.
        upcoming_only: If True, only return unsent or future-scheduled reminders.

    Returns:
        List of reminder dicts.
    """
    now = datetime.now(timezone.utc).isoformat()

    with get_db() as conn:
        if upcoming_only:
            rows = conn.execute(
                """
                SELECT * FROM reminders
                WHERE phone = ? AND (sent = 0 OR scheduled_at >= ?)
                ORDER BY scheduled_at ASC
                """,
                (phone, now),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM reminders WHERE phone = ? ORDER BY scheduled_at ASC",
                (phone,),
            ).fetchall()

    return [dict(row) for row in rows]


def get_pending_reminders() -> list[dict]:
    """
    Fetch all unsent reminders whose scheduled_at <= now.

    Returns:
        List of reminder dicts ready to be processed.
    """
    now = datetime.now(timezone.utc).isoformat()

    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT * FROM reminders
            WHERE sent = 0 AND scheduled_at <= ?
            ORDER BY scheduled_at ASC
            """,
            (now,),
        ).fetchall()

    return [dict(row) for row in rows]


def mark_reminder_sent(reminder_id: str):
    """Mark a reminder as sent with the current timestamp."""
    now = datetime.now(timezone.utc).isoformat()

    with get_db() as conn:
        conn.execute(
            "UPDATE reminders SET sent = 1, sent_at = ? WHERE id = ?",
            (now, reminder_id),
        )


def mark_reminder_failed(reminder_id: str):
    """
    Mark a reminder as failed (still unsent, but logged).
    We leave sent=0 so the scheduler retries on the next tick.
    In production you'd want a retry counter; omitted for simplicity.
    """
    pass  # Scheduler will retry next minute


def delete_reminder(reminder_id: str) -> bool:
    """
    Delete a reminder by ID.

    Returns:
        True if a row was deleted, False if not found.
    """
    with get_db() as conn:
        cursor = conn.execute(
            "DELETE FROM reminders WHERE id = ?", (reminder_id,)
        )
        return cursor.rowcount > 0


def get_reminder_by_id(reminder_id: str) -> dict | None:
    """Fetch a single reminder by its ID."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM reminders WHERE id = ?", (reminder_id,)
        ).fetchone()
    return dict(row) if row else None

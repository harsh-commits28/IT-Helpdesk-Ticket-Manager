"""
database.py
===========
SQLite database layer for the IT Helpdesk Ticket Manager.

This module owns every direct interaction with ``helpdesk.db``.
Only the Flask REST API (api.py) calls these functions, so all
database operations flow through the API layer.
"""

import os
import sqlite3
from contextlib import contextmanager
from datetime import date

# Names are fixed by the assignment specification - do not change them.
DB_NAME = "helpdesk.db"
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), DB_NAME)

TABLE_NAME = "tickets"
VALID_STATUSES = ("Open", "Assigned", "Closed")


def get_connection():
    """Open a connection to helpdesk.db with row access by column name."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def _connection():
    """Context manager that always closes the connection (sqlite3's own
    context manager commits but does not close)."""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    """Create helpdesk.db and the tickets table when they do not exist."""
    with _connection() as conn:
        conn.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
                ticket_id   INTEGER PRIMARY KEY AUTOINCREMENT,
                raised_by   TEXT NOT NULL,
                issue_type  TEXT NOT NULL,
                raised_date TEXT NOT NULL,
                status      TEXT NOT NULL CHECK (status IN ('Open', 'Assigned', 'Closed'))
            )
            """
        )
        # Non-structural performance indexes: these do not change the required
        # tickets table or its five columns.
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_tickets_status "
            "ON tickets (status)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_tickets_issue_type "
            "ON tickets (issue_type)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_tickets_raised_date "
            "ON tickets (raised_date)"
        )
        conn.commit()


def validate_ticket(raised_by, issue_type, raised_date, status):
    """Validate ticket fields. Returns (is_valid, error_message)."""
    if not str(raised_by).strip():
        return False, "Raised By must not be empty."
    if not str(issue_type).strip():
        return False, "Issue Type must not be empty."
    if not str(raised_date).strip():
        return False, "Raised Date must not be empty."
    try:
        date.fromisoformat(str(raised_date).strip())
    except ValueError:
        return False, "Raised Date must be a valid date in YYYY-MM-DD format."
    if status not in VALID_STATUSES:
        return False, "Status must be one of: Open, Assigned, Closed."
    return True, ""


def fetch_all_tickets():
    """Return every ticket as a list of dictionaries."""
    init_db()
    with _connection() as conn:
        rows = conn.execute(
            f"SELECT ticket_id, raised_by, issue_type, raised_date, status "
            f"FROM {TABLE_NAME} ORDER BY ticket_id"
        ).fetchall()
    return [dict(row) for row in rows]


def get_ticket(ticket_id):
    """Return a single ticket as a dictionary, or None."""
    init_db()
    with _connection() as conn:
        row = conn.execute(
            f"SELECT ticket_id, raised_by, issue_type, raised_date, status "
            f"FROM {TABLE_NAME} WHERE ticket_id = ?",
            (ticket_id,),
        ).fetchone()
    return dict(row) if row else None


def insert_ticket(raised_by, issue_type, raised_date, status):
    """Insert a ticket using a parameterized query. Returns the new ticket_id."""
    init_db()
    with _connection() as conn:
        cursor = conn.execute(
            f"INSERT INTO {TABLE_NAME} (raised_by, issue_type, raised_date, status) "
            f"VALUES (?, ?, ?, ?)",
            (raised_by.strip(), issue_type.strip(), raised_date.strip(), status),
        )
        conn.commit()
        return cursor.lastrowid


def update_ticket(ticket_id, raised_by, issue_type, raised_date, status):
    """Update an existing ticket. Returns True if a row was updated."""
    init_db()
    with _connection() as conn:
        cursor = conn.execute(
            f"UPDATE {TABLE_NAME} "
            f"SET raised_by = ?, issue_type = ?, raised_date = ?, status = ? "
            f"WHERE ticket_id = ?",
            (raised_by.strip(), issue_type.strip(), raised_date.strip(), status, ticket_id),
        )
        conn.commit()
        return cursor.rowcount > 0


def delete_ticket(ticket_id):
    """Delete a ticket. Returns True if a row was deleted."""
    init_db()
    with _connection() as conn:
        cursor = conn.execute(
            f"DELETE FROM {TABLE_NAME} WHERE ticket_id = ?", (ticket_id,)
        )
        conn.commit()
        return cursor.rowcount > 0


def get_total_tickets():
    """Return the total number of tickets from the database."""
    init_db()
    with _connection() as conn:
        return conn.execute(f"SELECT COUNT(*) FROM {TABLE_NAME}").fetchone()[0]


def get_most_common_issue():
    """
    Return (issue_type, count) for the most frequent issue type,
    or (None, 0) when the table is empty.
    """
    init_db()
    with _connection() as conn:
        row = conn.execute(
            f"SELECT issue_type, COUNT(*) AS cnt FROM {TABLE_NAME} "
            f"GROUP BY issue_type ORDER BY cnt DESC, issue_type ASC LIMIT 1"
        ).fetchone()
    if row is None:
        return None, 0
    return row["issue_type"], row["cnt"]


def get_issue_distribution():
    """Return {issue_type, count} for every issue type, ordered by frequency."""
    init_db()
    with _connection() as conn:
        rows = conn.execute(
            f"SELECT issue_type, COUNT(*) AS cnt FROM {TABLE_NAME} "
            f"GROUP BY issue_type ORDER BY cnt DESC, issue_type ASC"
        ).fetchall()
    return [{"issue_type": row["issue_type"], "count": row["cnt"]} for row in rows]


def get_status_summary():
    """Return counts for Open, Assigned and Closed from the database."""
    init_db()
    summary = {status: 0 for status in VALID_STATUSES}
    with _connection() as conn:
        rows = conn.execute(
            f"SELECT status, COUNT(*) AS cnt FROM {TABLE_NAME} GROUP BY status"
        ).fetchall()
    for row in rows:
        summary[row["status"]] = row["cnt"]
    return summary

# database.py
# Database logic for microscope size calculator
# Used by both GUI (gui.py) and Web App (app.py)

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "microscope.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS calculations (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            username        TEXT    NOT NULL,
            microscope_type TEXT    NOT NULL,
            magnification   INTEGER NOT NULL,
            measured_size   REAL    NOT NULL,
            real_size       REAL    NOT NULL,
            unit            TEXT    NOT NULL,
            image_filename  TEXT,
            timestamp       TEXT    NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def save_calculation(username: str, microscope_type: str, magnification: int,
                     measured_size: float, real_size: float, unit: str,
                     image_filename: str = None) -> int:
    """Insert a calculation record and return its id."""
    conn = get_connection()
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO calculations
            (username, microscope_type, magnification, measured_size, real_size, unit, image_filename, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (username, microscope_type, magnification, measured_size, real_size, unit, image_filename, timestamp))
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def get_all_calculations():
    """Return all calculation records as a list of dicts."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM calculations ORDER BY timestamp DESC")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_calculations_by_user(username: str):
    """Return calculations for a specific user."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM calculations WHERE username=? ORDER BY timestamp DESC", (username,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def delete_calculation(record_id: int) -> bool:
    """Delete a record by id. Returns True if a row was deleted."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM calculations WHERE id=?", (record_id,))
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0

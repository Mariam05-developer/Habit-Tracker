"""All the SQLite code for the habit tracker."""

import sqlite3
from datetime import date

DB_PATH = "habits.db"


def run_query(sql, params=()):
    """Run one SQL statement, save any changes, and return the rows."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row  # lets us write row["name"]
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        rows = connection.execute(sql, params).fetchall()
        connection.commit()
        return rows
    finally:
        connection.close()


def init_db():
    run_query("""
        CREATE TABLE IF NOT EXISTS habits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            frequency TEXT NOT NULL CHECK (frequency IN ('daily', 'weekly')),
            created_on TEXT NOT NULL
        )
    """)
    # The primary key stops the same habit being logged twice on one day.
    run_query("""
        CREATE TABLE IF NOT EXISTS completions (
            habit_id INTEGER NOT NULL REFERENCES habits (id) ON DELETE CASCADE,
            done_on TEXT NOT NULL,
            PRIMARY KEY (habit_id, done_on)
        )
    """)


def get_habits():
    return run_query("SELECT * FROM habits ORDER BY frequency, id")


def get_habit(habit_id):
    rows = run_query("SELECT * FROM habits WHERE id = ?", (habit_id,))
    return rows[0] if rows else None


def add_habit(name, frequency, created_on):
    run_query(
        "INSERT INTO habits (name, frequency, created_on) VALUES (?, ?, ?)",
        (name, frequency, created_on.isoformat()),
    )


def delete_habit(habit_id):
    # ON DELETE CASCADE removes the habit's completions too.
    run_query("DELETE FROM habits WHERE id = ?", (habit_id,))


def get_completions(habit_id):
    rows = run_query("SELECT done_on FROM completions WHERE habit_id = ?", (habit_id,))
    return [date.fromisoformat(row["done_on"]) for row in rows]


def add_completion(habit_id, day):
    run_query(
        "INSERT OR IGNORE INTO completions (habit_id, done_on) VALUES (?, ?)",
        (habit_id, day.isoformat()),
    )


def remove_completion(habit_id, day):
    run_query(
        "DELETE FROM completions WHERE habit_id = ? AND done_on = ?",
        (habit_id, day.isoformat()),
    )

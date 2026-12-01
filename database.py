
import sqlite3

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_NAME = os.path.join(BASE_DIR, "project_hub.db")


def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row

    # Enable foreign-key support
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    connection = get_connection()

    # Create projects table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT DEFAULT ''
        )
    """)

    # Create tasks table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            completed INTEGER DEFAULT 0,
            project_id INTEGER,
            FOREIGN KEY (project_id) REFERENCES projects(id)
                ON DELETE SET NULL
        )
    """)

    # Check existing task columns
    columns = {
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(tasks)"
        ).fetchall()
    }

    # Add priority column if missing
    if "priority" not in columns:
        connection.execute("""
            ALTER TABLE tasks
            ADD COLUMN priority TEXT DEFAULT 'Medium'
        """)

    # Add status column if missing
    if "status" not in columns:
        connection.execute("""
            ALTER TABLE tasks
            ADD COLUMN status TEXT DEFAULT 'To-do'
        """)

    # Synchronize completed tasks with their status
    connection.execute("""
        UPDATE tasks
        SET status = 'Completed'
        WHERE completed = 1
    """)

    connection.execute("""
        UPDATE tasks
        SET completed = 1
        WHERE status = 'Completed'
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    initialize_database()
    print("Database and tables created successfully!")

import mysql.connector

from app.config import DB_CONFIG


def get_connection():
    """Open a new MySQL connection using the settings from the .env file."""
    return mysql.connector.connect(**DB_CONFIG)


def fetch_all(sql, params=None):
    """Run a SELECT query and return all rows as a list of dictionaries."""
    connection = get_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(sql, params or ())
        return cursor.fetchall()
    finally:
        connection.close()


def fetch_one(sql, params=None):
    """Run a SELECT query and return the first row (or None)."""
    connection = get_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(sql, params or ())
        return cursor.fetchone()
    finally:
        connection.close()


def execute(sql, params=None):
    """Run an INSERT, UPDATE or DELETE query.

    Returns (last_inserted_id, number_of_rows_changed).
    """
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(sql, params or ())
        connection.commit()
        return cursor.lastrowid, cursor.rowcount
    finally:
        connection.close()

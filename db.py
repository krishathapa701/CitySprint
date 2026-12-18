import os
from pathlib import Path
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "citysprint_db"),
    "autocommit": False,
}

def server_connection():
    cfg = DB_CONFIG.copy()
    cfg.pop("database", None)
    cfg.pop("autocommit", None)
    return mysql.connector.connect(**cfg)

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def initialize_database():
    """Create the database and required tables from schema.sql."""
    server = server_connection()
    try:
        cur = server.cursor()
        db_name = DB_CONFIG["database"].replace("`", "")
        cur.execute(
            f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        cur.close()
    finally:
        server.close()

    conn = get_connection()
    try:
        cur = conn.cursor()
        schema_path = Path(__file__).with_name("schema.sql")
        sql = schema_path.read_text(encoding="utf-8")
        statements = [s.strip() for s in sql.split(";") if s.strip()]
        for statement in statements:
            if statement.upper().startswith("CREATE DATABASE") or statement.upper() == "USE CITYSPRINT_DB":
                continue
            cur.execute(statement)
        conn.commit()
        cur.close()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def fetch_all(query, params=()):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(query, params)
        rows = cur.fetchall()
        cur.close()
        return rows
    finally:
        conn.close()

def fetch_one(query, params=()):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(query, params)
        row = cur.fetchone()
        cur.close()
        return row
    finally:
        conn.close()

def execute(query, params=()):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(query, params)
        conn.commit()
        result = cur.lastrowid
        cur.close()
        return result
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def transaction(callback):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        result = callback(cur)
        conn.commit()
        cur.close()
        return result
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

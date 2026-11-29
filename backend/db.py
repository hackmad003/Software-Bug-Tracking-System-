import os
from contextlib import closing
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "bug_tracker"),
    )


def query(sql, params=()):
    with closing(get_connection()) as conn:
        with closing(conn.cursor(dictionary=True)) as cur:
            cur.execute(sql, params)
            return cur.fetchall()


def execute(sql, params=()):
    with closing(get_connection()) as conn:
        with closing(conn.cursor()) as cur:
            cur.execute(sql, params)
            conn.commit()
            return cur.lastrowid

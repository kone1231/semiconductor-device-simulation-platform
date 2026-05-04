# database.py
# SQLite 数据库模块：负责用户、仿真记录的增删查改

import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path("data") / "app.db"


def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS simulation_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        vgs REAL,
        vds REAL,
        vth REAL,
        w_l REAL,
        mu REAL,
        cox REAL,
        lam REAL,
        temperature REAL,
        corner TEXT,
        region TEXT,
        ids_ma REAL,
        report_text TEXT,
        curve_json TEXT
    )
    """)

    conn.commit()
    conn.close()


def create_user(username, password_hash):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
            (username, password_hash, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        return True, "注册成功，请登录。"
    except sqlite3.IntegrityError:
        return False, "用户名已存在，请更换用户名。"
    finally:
        conn.close()


def get_user_by_username(username):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def save_simulation_record(user_id, param, result, report_text, curve_json):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO simulation_records (
        user_id, created_at, vgs, vds, vth, w_l, mu, cox, lam, temperature,
        corner, region, ids_ma, report_text, curve_json
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        param["vgs"],
        param["vds"],
        param["vth"],
        param["w_l"],
        param["mu"],
        param["cox"],
        param["lam"],
        param["temperature"],
        param["corner"],
        result["region"],
        result["ids_ma"],
        report_text,
        curve_json
    ))
    conn.commit()
    conn.close()


def get_records_by_user(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    SELECT * FROM simulation_records
    WHERE user_id = ?
    ORDER BY id DESC
    """, (user_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_record_by_id(record_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM simulation_records WHERE id = ?", (record_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def delete_record(record_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM simulation_records WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()

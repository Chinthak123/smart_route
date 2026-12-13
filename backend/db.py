import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.getenv("DB_PATH") or ("/tmp/logs.db" if os.getenv("VERCEL") else os.path.join(BASE_DIR, "logs.db"))


def run(sql, args=()):
    """Run one SQL command. Return (rows, id_of_new_row)."""
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    with con:                                   # saves changes automatically
        cur = con.execute(sql, args)            # ? placeholders block SQL injection
        rows = [dict(r) for r in cur.fetchall()]
    con.close()
    return rows, cur.lastrowid


run("""CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY, question TEXT, model TEXT,
    used_small INTEGER, saved REAL, feedback INTEGER,
    time TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")

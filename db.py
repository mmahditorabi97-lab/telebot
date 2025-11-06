import sqlite3

DB_NAME = "subscriptions.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            user_id INTEGER,
            channel TEXT,
            plan TEXT,
            start_date TEXT,
            end_date TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()


def add_subscription(user_id, channel, plan, start_date, end_date, status="pending"):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO subscriptions (user_id, channel, plan, start_date, end_date, status)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, channel, plan, start_date, end_date, status))
    conn.commit()
    conn.close()

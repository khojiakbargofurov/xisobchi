import sqlite3
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

DB_NAME = os.getenv("DATABASE_NAME", "finance_bot.db")

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Support for transactions (income/expense)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type TEXT NOT NULL, -- 'income' or 'expense'
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    # Support for limits
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS limits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            monthly_limit REAL NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, category)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            language TEXT,
            phone_number TEXT,
            full_name TEXT,
            joined_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Simple migration: Move data from expenses to transactions if transactions is empty
    cursor.execute("SELECT count(*) FROM transactions")
    if cursor.fetchone()[0] == 0:
        cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name='expenses'")
        if cursor.fetchone()[0] > 0:
            cursor.execute("INSERT INTO transactions (user_id, type, amount, category, description, timestamp) SELECT user_id, 'expense', amount, category, description, timestamp FROM expenses")
    
    conn.commit()
    conn.close()

def add_user(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (user_id,))
    conn.commit()
    conn.close()

def update_user_language(user_id, language):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET language = ? WHERE user_id = ?', (language, user_id))
    conn.commit()
    conn.close()

def update_user_phone(user_id, phone_number):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET phone_number = ? WHERE user_id = ?', (phone_number, user_id))
    conn.commit()
    conn.close()

def update_user_name(user_id, full_name):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET full_name = ? WHERE user_id = ?', (full_name, user_id))
    conn.commit()
    conn.close()

def get_user_language(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT language FROM users WHERE user_id = ?', (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

def get_all_users():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT user_id FROM users')
    users = [row[0] for row in cursor.fetchall()]
    conn.close()
    return users

def add_transaction(user_id, type, amount, category, description=None):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO transactions (user_id, type, amount, category, description)
        VALUES (?, ?, ?, ?, ?)
    ''', (user_id, type, amount, category, description))
    conn.commit()
    conn.close()

def get_transactions(user_id, type=None, period='daily'):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    where_clause = "WHERE user_id = ?"
    params = [user_id]
    
    if type:
        where_clause += " AND type = ?"
        params.append(type)
        
    if period == 'daily':
        where_clause += " AND date(timestamp) = date('now')"
    elif period == 'monthly':
        where_clause += " AND strftime('%m', timestamp) = strftime('%m', 'now') AND strftime('%Y', timestamp) = strftime('%Y', 'now')"
        
    query = f"SELECT category, SUM(amount) FROM transactions {where_clause} GROUP BY category"
    cursor.execute(query, params)
    data = cursor.fetchall()
    conn.close()
    return data

def get_balance(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(CASE WHEN type='income' THEN amount ELSE -amount END) FROM transactions WHERE user_id = ?", (user_id,))
    balance = cursor.fetchone()[0] or 0
    conn.close()
    return balance


def set_limit(user_id, category, monthly_limit):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO limits (user_id, category, monthly_limit)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id, category) DO UPDATE SET monthly_limit = excluded.monthly_limit
    ''', (user_id, category, monthly_limit))
    conn.commit()
    conn.close()

def get_limits(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT category, monthly_limit FROM limits WHERE user_id = ?", (user_id,))
    data = cursor.fetchall()
    conn.close()
    return data

def get_recent_transactions(user_id, limit=3):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT type, amount, category, timestamp, description 
        FROM transactions 
        WHERE user_id = ? 
        ORDER BY timestamp DESC 
        LIMIT ?
    ''', (user_id, limit))
    data = cursor.fetchall()
    conn.close()
    return data

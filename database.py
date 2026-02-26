import sqlite3
import os
from dotenv import load_dotenv
import logging

load_dotenv()

DB_NAME = os.getenv("DATABASE_NAME", "finance_bot.db")
logger = logging.getLogger(__name__)

from contextlib import contextmanager

@contextmanager
def get_db_conn():
    conn = sqlite3.connect(DB_NAME, timeout=10.0)
    # Enable Write-Ahead Logging for better concurrency handling between Web API and Bot
    conn.execute("PRAGMA journal_mode=WAL;")
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    try:
        with get_db_conn() as conn:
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
    except Exception as e:
        logger.error(f"Error initializing database: {e}")

def add_user(user_id):
    try:
        with get_db_conn() as conn:
            cursor = conn.cursor()
            cursor.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (user_id,))
            conn.commit()
    except Exception as e:
        logger.error(f"Error adding user {user_id}: {e}")

def clear_user_data(user_id):
    """Resets all transactions and limits for a user."""
    try:
        with get_db_conn() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM transactions WHERE user_id = ?', (user_id,))
            cursor.execute('DELETE FROM limits WHERE user_id = ?', (user_id,))
            conn.commit()
            logger.info(f"Data reset for user {user_id}")
    except Exception as e:
        logger.error(f"Error clearing data for user {user_id}: {e}")

def update_user_language(user_id, language):
    try:
        with get_db_conn() as conn:
            cursor = conn.cursor()
            cursor.execute('UPDATE users SET language = ? WHERE user_id = ?', (language, user_id))
            conn.commit()
    except Exception as e:
        logger.error(f"Error updating language for user {user_id}: {e}")

def update_user_phone(user_id, phone_number):
    try:
        with get_db_conn() as conn:
            cursor = conn.cursor()
            cursor.execute('UPDATE users SET phone_number = ? WHERE user_id = ?', (phone_number, user_id))
            conn.commit()
    except Exception as e:
        logger.error(f"Error updating phone for user {user_id}: {e}")

def update_user_name(user_id, full_name):
    try:
        with get_db_conn() as conn:
            cursor = conn.cursor()
            cursor.execute('UPDATE users SET full_name = ? WHERE user_id = ?', (full_name, user_id))
            conn.commit()
    except Exception as e:
        logger.error(f"Error updating name for user {user_id}: {e}")

def get_user_language(user_id):
    try:
        with get_db_conn() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT language FROM users WHERE user_id = ?', (user_id,))
            row = cursor.fetchone()
            return row[0] if row else None
    except Exception as e:
        logger.error(f"Error getting language for user {user_id}: {e}")
        return None

def get_all_users():
    try:
        with get_db_conn() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT user_id FROM users')
            return [row[0] for row in cursor.fetchall()]
    except Exception as e:
        logger.error(f"Error getting all users: {e}")
        return []

def add_transaction(user_id, type, amount, category, description=None):
    try:
        with get_db_conn() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO transactions (user_id, type, amount, category, description)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, type, amount, category, description))
            conn.commit()
    except Exception as e:
        logger.error(f"Error adding transaction for user {user_id}: {e}")

def get_transactions(user_id, type=None, period='daily'):
    try:
        with get_db_conn() as conn:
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
            return cursor.fetchall()
    except Exception as e:
        logger.error(f"Error getting transactions for user {user_id}: {e}")
        return []

def get_balance(user_id):
    try:
        with get_db_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT SUM(CASE WHEN type='income' THEN amount ELSE -amount END) FROM transactions WHERE user_id = ?", (user_id,))
            return cursor.fetchone()[0] or 0
    except Exception as e:
        logger.error(f"Error getting balance for user {user_id}: {e}")
        return 0


def set_limit(user_id, category, monthly_limit):
    try:
        with get_db_conn() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO limits (user_id, category, monthly_limit)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id, category) DO UPDATE SET monthly_limit = excluded.monthly_limit
            ''', (user_id, category, monthly_limit))
            conn.commit()
    except Exception as e:
        logger.error(f"Error setting limit for user {user_id}: {e}")

def get_limits(user_id):
    try:
        with get_db_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT category, monthly_limit FROM limits WHERE user_id = ?", (user_id,))
            return cursor.fetchall()
    except Exception as e:
        logger.error(f"Error getting limits for user {user_id}: {e}")
        return []

def get_recent_transactions(user_id, limit=3):
    try:
        with get_db_conn() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT type, amount, category, timestamp, description 
                FROM transactions 
                WHERE user_id = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (user_id, limit))
            return cursor.fetchall()
    except Exception as e:
        logger.error(f"Error getting recent transactions for user {user_id}: {e}")
        return []

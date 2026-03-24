# ============================================
# DATABASE.PY - РАБОТА С БАЗОЙ ДАННЫХ
# ============================================

import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_name="couple_bot.db"):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_tables()
    
    def create_tables(self):
        # Таблица пользователей
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                partner_id INTEGER,
                joined_date TEXT
            )
        ''')
        
        # Таблица заданий
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_type TEXT,
                task_text TEXT,
                category TEXT
            )
        ''')
        
        # Таблица выполненных заданий
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS completed_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER,
                user_id INTEGER,
                partner_id INTEGER,
                answer TEXT,
                completed_date TEXT,
                status TEXT DEFAULT 'pending'
            )
        ''')
        
        self.conn.commit()
    
    def add_user(self, user_id, username):
        self.cursor.execute('''
            INSERT OR IGNORE INTO users (user_id, username, joined_date)
            VALUES (?, ?, ?)
        ''', (user_id, username, datetime.now().isoformat()))
        self.conn.commit()
    
    def link_couple(self, user1_id, user2_id):
        self.cursor.execute('UPDATE users SET partner_id = ? WHERE user_id = ?', (user2_id, user1_id))
        self.cursor.execute('UPDATE users SET partner_id = ? WHERE user_id = ?', (user1_id, user2_id))
        self.conn.commit()
    
    def get_partner(self, user_id):
        self.cursor.execute('SELECT partner_id FROM users WHERE user_id = ?', (user_id,))
        result = self.cursor.fetchone()
        return result[0] if result else None
    
    def save_task(self, task_type, task_text, category):
        self.cursor.execute('''
            INSERT INTO tasks (task_type, task_text, category)
            VALUES (?, ?, ?)
        ''', (task_type, task_text, category))
        self.conn.commit()
    
    def get_random_task(self, task_type):
        self.cursor.execute('''
            SELECT * FROM tasks WHERE task_type = ? ORDER BY RANDOM() LIMIT 1
        ''', (task_type,))
        return self.cursor.fetchone()
    
    def save_completed_task(self, task_id, user_id, partner_id, answer):
        self.cursor.execute('''
            INSERT INTO completed_tasks (task_id, user_id, partner_id, answer, completed_date, status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (task_id, user_id, partner_id, answer, datetime.now().isoformat(), 'completed'))
        self.conn.commit()
    
    def get_pending_tasks(self, user_id):
        self.cursor.execute('''
            SELECT ct.*, t.task_text, t.task_type 
            FROM completed_tasks ct
            JOIN tasks t ON ct.task_id = t.id
            WHERE ct.partner_id = ? AND ct.status = 'pending'
        ''', (user_id,))
        return self.cursor.fetchall()
    
    def get_history(self, user_id, limit=10):
        self.cursor.execute('''
            SELECT t.task_text, ct.answer, ct.completed_date, u.username
            FROM completed_tasks ct
            JOIN tasks t ON ct.task_id = t.id
            JOIN users u ON ct.user_id = u.user_id
            WHERE ct.user_id = ? OR ct.partner_id = ?
            ORDER BY ct.completed_date DESC LIMIT ?
        ''', (user_id, user_id, limit))
        return self.cursor.fetchall()
    
    def is_couple_linked(self, user_id):
        partner = self.get_partner(user_id)
        return partner is not None
    
    def get_task_by_id(self, task_id):
        self.cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
        return self.cursor.fetchone()
    
    def task_exists(self, task_text):
        self.cursor.execute('SELECT id FROM tasks WHERE task_text = ?', (task_text,))
        return self.cursor.fetchone() is not None

    def close(self):
        self.conn.close()
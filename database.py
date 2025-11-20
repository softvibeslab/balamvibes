import os
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime
import json

class Database:
    def __init__(self):
        self.database_url = os.environ.get('DATABASE_URL')
        self.init_database()
    
    def get_connection(self):
        return psycopg2.connect(self.database_url)
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id SERIAL PRIMARY KEY,
                username VARCHAR(100) NOT NULL,
                user_name VARCHAR(200) NOT NULL,
                role VARCHAR(50) NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_metrics (
                id SERIAL PRIMARY KEY,
                username VARCHAR(100) NOT NULL,
                metric_type VARCHAR(100) NOT NULL,
                metric_data JSONB NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notifications (
                id SERIAL PRIMARY KEY,
                username VARCHAR(100) NOT NULL,
                notification_type VARCHAR(100) NOT NULL,
                title VARCHAR(500) NOT NULL,
                message TEXT NOT NULL,
                is_read BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_chat_history_username 
            ON chat_history(username);
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_user_metrics_username 
            ON user_metrics(username, created_at DESC);
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_notifications_username 
            ON notifications(username, is_read, created_at DESC);
        """)
        
        conn.commit()
        cursor.close()
        conn.close()
    
    def save_message(self, username, user_name, role, content):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO chat_history (username, user_name, role, content)
            VALUES (%s, %s, %s, %s)
        """, (username, user_name, role, content))
        
        conn.commit()
        cursor.close()
        conn.close()
    
    def get_chat_history(self, username, limit=50):
        conn = self.get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT role, content, created_at
            FROM chat_history
            WHERE username = %s
            ORDER BY created_at DESC
            LIMIT %s
        """, (username, limit))
        
        messages = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return list(reversed([dict(msg) for msg in messages]))
    
    def clear_chat_history(self, username):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            DELETE FROM chat_history
            WHERE username = %s
        """, (username,))
        
        conn.commit()
        cursor.close()
        conn.close()
    
    def save_metric(self, username, metric_type, metric_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO user_metrics (username, metric_type, metric_data)
            VALUES (%s, %s, %s)
        """, (username, metric_type, json.dumps(metric_data)))
        
        conn.commit()
        cursor.close()
        conn.close()
    
    def get_metrics(self, username, metric_type=None, days=7):
        conn = self.get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        if metric_type:
            cursor.execute("""
                SELECT metric_type, metric_data, created_at
                FROM user_metrics
                WHERE username = %s 
                AND metric_type = %s
                AND created_at >= NOW() - INTERVAL '%s days'
                ORDER BY created_at DESC
            """, (username, metric_type, days))
        else:
            cursor.execute("""
                SELECT metric_type, metric_data, created_at
                FROM user_metrics
                WHERE username = %s
                AND created_at >= NOW() - INTERVAL '%s days'
                ORDER BY created_at DESC
            """, (username, days))
        
        metrics = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return [dict(m) for m in metrics]
    
    def create_notification(self, username, notification_type, title, message):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO notifications (username, notification_type, title, message)
            VALUES (%s, %s, %s, %s)
        """, (username, notification_type, title, message))
        
        conn.commit()
        cursor.close()
        conn.close()
    
    def get_unread_notifications(self, username):
        conn = self.get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT id, notification_type, title, message, created_at
            FROM notifications
            WHERE username = %s AND is_read = FALSE
            ORDER BY created_at DESC
        """, (username,))
        
        notifications = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return [dict(n) for n in notifications]
    
    def mark_notification_read(self, notification_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE notifications
            SET is_read = TRUE
            WHERE id = %s
        """, (notification_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
    
    def get_all_notifications(self, username, limit=20):
        conn = self.get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT id, notification_type, title, message, is_read, created_at
            FROM notifications
            WHERE username = %s
            ORDER BY created_at DESC
            LIMIT %s
        """, (username, limit))
        
        notifications = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return [dict(n) for n in notifications]

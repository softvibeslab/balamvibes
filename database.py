import os
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime
import json
import hashlib
import hmac
import time

class Database:
    def __init__(self):
        self.database_url = os.environ.get('DATABASE_URL')
        self.init_database()
    
    def get_connection(self, max_retries=3):
        """Get database connection with retry logic for SSL errors"""
        for attempt in range(max_retries):
            try:
                return psycopg2.connect(self.database_url)
            except psycopg2.OperationalError as e:
                if attempt < max_retries - 1 and "SSL" in str(e):
                    time.sleep(0.5 * (attempt + 1))
                    continue
                raise
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Tabla de usuarios
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                user_type VARCHAR(50) NOT NULL,
                is_admin BOOLEAN DEFAULT FALSE,
                is_active BOOLEAN DEFAULT TRUE,
                ghl_api_token VARCHAR(255),
                ghl_location_id VARCHAR(100),
                ghl_user_id VARCHAR(100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # Tabla de perfiles de usuario
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profiles (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
                full_name VARCHAR(200),
                phone VARCHAR(20),
                timezone VARCHAR(50),
                avatar_url VARCHAR(500),
                bio TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # Tabla de threads de chat
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_threads (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                title VARCHAR(300),
                context_summary TEXT,
                is_pinned BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # Tabla de mensajes de chat
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id SERIAL PRIMARY KEY,
                thread_id INTEGER NOT NULL REFERENCES chat_threads(id) ON DELETE CASCADE,
                role VARCHAR(50) NOT NULL,
                content TEXT NOT NULL,
                metadata JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # Tabla de configuración de usuario
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_settings (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
                theme VARCHAR(50) DEFAULT 'light',
                language VARCHAR(10) DEFAULT 'es',
                notifications_enabled BOOLEAN DEFAULT TRUE,
                email_digest BOOLEAN DEFAULT FALSE,
                settings JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # Tabla de cache GHL
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ghl_sync_cache (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                cache_type VARCHAR(50) NOT NULL,
                data JSONB NOT NULL,
                last_sync TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # Tabla original de chat_history (mantener compatibilidad)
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
        
        # Tabla de métricas de usuario
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_metrics (
                id SERIAL PRIMARY KEY,
                username VARCHAR(100) NOT NULL,
                metric_type VARCHAR(100) NOT NULL,
                metric_data JSONB NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # Tabla de notificaciones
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
        
        # Índices para performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_users_username 
            ON users(username);
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_chat_threads_user_id 
            ON chat_threads(user_id, created_at DESC);
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_chat_messages_thread_id 
            ON chat_messages(thread_id, created_at DESC);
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
    
    # ==================== USER MANAGEMENT ====================
    
    def user_exists(self, username):
        """Verificar si usuario existe"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result is not None
    
    def create_user(self, username, password, email, user_type, ghl_api_token=None, ghl_location_id=None, ghl_user_id=None, full_name=None):
        """Crear nuevo usuario"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        password_hash = self.hash_password(password)
        
        try:
            cursor.execute("""
                INSERT INTO users (username, password_hash, email, user_type, ghl_api_token, ghl_location_id, ghl_user_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (username, password_hash, email, user_type, ghl_api_token, ghl_location_id, ghl_user_id))
            
            user_id = cursor.fetchone()[0]
            
            # Crear perfil
            cursor.execute("""
                INSERT INTO user_profiles (user_id, full_name)
                VALUES (%s, %s)
            """, (user_id, full_name or username))
            
            # Crear configuración
            cursor.execute("""
                INSERT INTO user_settings (user_id)
                VALUES (%s)
            """, (user_id,))
            
            conn.commit()
            cursor.close()
            conn.close()
            return True, user_id
        except psycopg2.IntegrityError:
            conn.rollback()
            cursor.close()
            conn.close()
            return False, None
        except Exception as e:
            conn.rollback()
            cursor.close()
            conn.close()
            return False, str(e)
    
    def authenticate_user(self, username, password):
        """Autenticar usuario y retornar datos"""
        conn = self.get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        password_hash = self.hash_password(password)
        
        cursor.execute("""
            SELECT id, username, email, user_type, is_admin, is_active, ghl_api_token, ghl_location_id, ghl_user_id
            FROM users
            WHERE username = %s AND password_hash = %s AND is_active = TRUE
        """, (username, password_hash))
        
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        return dict(user) if user else None
    
    def get_user_by_username(self, username):
        """Obtener datos completos del usuario"""
        conn = self.get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT u.*, up.full_name, up.phone, up.timezone, up.avatar_url
            FROM users u
            LEFT JOIN user_profiles up ON u.id = up.user_id
            WHERE u.username = %s
        """, (username,))
        
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        return dict(user) if user else None
    
    def get_user_by_id(self, user_id):
        """Obtener usuario por ID"""
        conn = self.get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT u.*, up.full_name, up.phone, up.timezone, up.avatar_url
            FROM users u
            LEFT JOIN user_profiles up ON u.id = up.user_id
            WHERE u.id = %s
        """, (user_id,))
        
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        return dict(user) if user else None
    
    def get_all_users(self, user_type=None):
        """Obtener todos los usuarios (con filtro opcional)"""
        conn = self.get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        if user_type:
            cursor.execute("""
                SELECT u.*, up.full_name, up.phone, up.timezone
                FROM users u
                LEFT JOIN user_profiles up ON u.id = up.user_id
                WHERE u.user_type = %s
                ORDER BY u.created_at DESC
            """, (user_type,))
        else:
            cursor.execute("""
                SELECT u.*, up.full_name, up.phone, up.timezone
                FROM users u
                LEFT JOIN user_profiles up ON u.id = up.user_id
                ORDER BY u.created_at DESC
            """)
        
        users = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return [dict(u) for u in users]
    
    def update_user(self, user_id, **kwargs):
        """Actualizar datos del usuario"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        allowed_fields = {'email', 'user_type', 'is_active', 'is_admin', 'ghl_api_token', 'ghl_location_id', 'ghl_user_id'}
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not updates:
            cursor.close()
            conn.close()
            return True
        
        set_clause = ", ".join([f"{k} = %s" for k in updates.keys()])
        values = list(updates.values()) + [user_id]
        
        cursor.execute(f"""
            UPDATE users
            SET {set_clause}, updated_at = NOW()
            WHERE id = %s
        """, values)
        
        conn.commit()
        cursor.close()
        conn.close()
        return True
    
    def update_user_profile(self, user_id, full_name=None, phone=None, timezone=None):
        """Actualizar perfil del usuario"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE user_profiles
            SET full_name = COALESCE(%s, full_name),
                phone = COALESCE(%s, phone),
                timezone = COALESCE(%s, timezone),
                updated_at = NOW()
            WHERE user_id = %s
        """, (full_name, phone, timezone, user_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        return True
    
    def change_password(self, user_id, old_password, new_password):
        """Cambiar contraseña del usuario"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        old_hash = self.hash_password(old_password)
        new_hash = self.hash_password(new_password)
        
        cursor.execute("""
            UPDATE users
            SET password_hash = %s, updated_at = NOW()
            WHERE id = %s AND password_hash = %s
        """, (new_hash, user_id, old_hash))
        
        conn.commit()
        affected = cursor.rowcount
        cursor.close()
        conn.close()
        
        return affected > 0
    
    def delete_user(self, user_id):
        """Desactivar usuario (soft delete)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE users
            SET is_active = FALSE, updated_at = NOW()
            WHERE id = %s
        """, (user_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        return True
    
    # ==================== CHAT MANAGEMENT ====================
    
    def create_chat_thread(self, user_id, title="Sin título"):
        """Crear nuevo thread de conversación"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO chat_threads (user_id, title)
            VALUES (%s, %s)
            RETURNING id
        """, (user_id, title))
        
        thread_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        return thread_id
    
    def get_chat_threads(self, user_id, limit=50):
        """Obtener todos los threads de un usuario"""
        conn = self.get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT id, title, context_summary, is_pinned, created_at, updated_at,
                   (SELECT COUNT(*) FROM chat_messages WHERE thread_id = chat_threads.id) as message_count
            FROM chat_threads
            WHERE user_id = %s
            ORDER BY is_pinned DESC, updated_at DESC
            LIMIT %s
        """, (user_id, limit))
        
        threads = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return [dict(t) for t in threads]
    
    def get_chat_thread_messages(self, thread_id):
        """Obtener todos los mensajes de un thread"""
        conn = self.get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT role, content, metadata, created_at
            FROM chat_messages
            WHERE thread_id = %s
            ORDER BY created_at ASC
        """, (thread_id,))
        
        messages = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return [dict(m) for m in messages]
    
    def save_chat_message(self, thread_id, role, content, metadata=None):
        """Guardar mensaje en un thread"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO chat_messages (thread_id, role, content, metadata)
            VALUES (%s, %s, %s, %s)
        """, (thread_id, role, content, json.dumps(metadata) if metadata else None))
        
        # Actualizar updated_at del thread
        cursor.execute("""
            UPDATE chat_threads
            SET updated_at = NOW()
            WHERE id = %s
        """, (thread_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
    
    def delete_chat_thread(self, thread_id):
        """Eliminar un thread completo"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM chat_threads WHERE id = %s", (thread_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        return True
    
    # ==================== LEGACY METHODS (COMPATIBILITY) ====================
    
    def save_message(self, username, user_name, role, content):
        """Método legacy para compatibilidad"""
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
        """Método legacy para compatibilidad"""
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
        """Método legacy para compatibilidad"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM chat_history WHERE username = %s", (username,))
        
        conn.commit()
        cursor.close()
        conn.close()
    
    def save_metric(self, username, metric_type, metric_data):
        """Método legacy para compatibilidad"""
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
        """Método legacy para compatibilidad"""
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
        """Método legacy para compatibilidad"""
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
        """Método legacy para compatibilidad"""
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
        """Método legacy para compatibilidad"""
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
        """Método legacy para compatibilidad"""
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
    
    # ===========================================
    # GHL PREFERENCES
    # ===========================================
    
    def get_user_ghl_preferences(self, user_id):
        """
        Obtiene las preferencias de GoHighLevel del usuario
        
        Returns:
            dict: {
                'client_type': 'api_rest' | 'mcp',
                'report_style': 'complete' | 'interactive',
                ...otros settings
            }
        """
        conn = self.get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Asegurar que existe un registro de settings para el usuario
        cursor.execute("""
            INSERT INTO user_settings (user_id, settings)
            VALUES (%s, %s::jsonb)
            ON CONFLICT (user_id) DO NOTHING
        """, (user_id, json.dumps({})))
        conn.commit()
        
        cursor.execute("""
            SELECT settings FROM user_settings WHERE user_id = %s
        """, (user_id,))
        
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if row and row['settings']:
            settings = row['settings']
        else:
            settings = {}
        
        # Defaults
        return {
            'client_type': settings.get('ghl_client_type', 'api_rest'),
            'report_style': settings.get('report_style', 'complete'),
            **settings
        }
    
    def update_user_ghl_preferences(self, user_id, preferences):
        """
        Actualiza las preferencias de GoHighLevel del usuario
        
        Args:
            user_id: ID del usuario
            preferences: dict con keys como 'client_type', 'report_style', etc.
        """
        conn = self.get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Obtener settings actuales
        cursor.execute("""
            SELECT settings FROM user_settings WHERE user_id = %s
        """, (user_id,))
        
        row = cursor.fetchone()
        current_settings = row['settings'] if row and row['settings'] else {}
        
        # Mapear client_type a ghl_client_type para consistencia
        if 'client_type' in preferences:
            current_settings['ghl_client_type'] = preferences['client_type']
        if 'report_style' in preferences:
            current_settings['report_style'] = preferences['report_style']
        
        # Actualizar otros campos
        for key, value in preferences.items():
            if key not in ['client_type', 'report_style']:
                current_settings[key] = value
        
        # Guardar
        cursor.execute("""
            UPDATE user_settings
            SET settings = %s::jsonb,
                updated_at = CURRENT_TIMESTAMP
            WHERE user_id = %s
        """, (json.dumps(current_settings), user_id))
        
        conn.commit()
        cursor.close()
        conn.close()

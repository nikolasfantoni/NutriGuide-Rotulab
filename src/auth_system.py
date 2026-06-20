"""
auth_system.py

Authentication and user management system for NutriGuide
"""

import sqlite3
import hashlib
import secrets
from datetime import datetime, timedelta
from contextlib import contextmanager

class AuthSystem:
    """Handles user authentication, sessions, and recipe history"""
    
    def __init__(self, db_path='../data/taco_database.db'):
        self.db_path = db_path
        self._initialize_tables()
        self._create_default_users()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def _initialize_tables(self):
        """Create users, sessions, and recipe_history tables"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('user', 'admin')),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP
                )
            """)
            
            # Sessions table (for tracking active sessions)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    session_token TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            """)
            
            # Recipe history table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS recipe_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    recipe_name TEXT,
                    ingredients TEXT NOT NULL,
                    portion_size REAL NOT NULL,
                    total_weight REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            """)
            
            conn.commit()
            print("✅ [Auth] Database tables initialized")
    
    def _create_default_users(self):
        """Create default admin and user accounts if they don't exist"""
        try:
            # Create admin user
            self.create_user('admin', 'admin123', 'admin')
            print("✅ [Auth] Default admin created (username: admin, password: admin123)")
        except Exception:
            pass  # User already exists
        
        try:
            # Create demo user
            self.create_user('user', 'user123', 'user')
            print("✅ [Auth] Default user created (username: user, password: user123)")
        except Exception:
            pass  # User already exists
    
    def _hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_user(self, username, password, role='user'):
        """Create a new user"""
        password_hash = self._hash_password(password)
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (username, password_hash, role)
                VALUES (?, ?, ?)
            """, (username, password_hash, role))
            conn.commit()
            return cursor.lastrowid
    
    def authenticate(self, username, password):
        """Authenticate user and return user info if successful"""
        password_hash = self._hash_password(password)
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, username, role
                FROM users
                WHERE username = ? AND password_hash = ?
            """, (username, password_hash))
            
            user = cursor.fetchone()
            
            if user:
                # Update last login
                cursor.execute("""
                    UPDATE users
                    SET last_login = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (user['id'],))
                conn.commit()
                
                return {
                    'id': user['id'],
                    'username': user['username'],
                    'role': user['role']
                }
        
        return None
    
    def create_session(self, user_id, duration_hours=24):
        """Create a new session for user"""
        session_token = secrets.token_urlsafe(32)
        expires_at = datetime.now() + timedelta(hours=duration_hours)
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO sessions (user_id, session_token, expires_at)
                VALUES (?, ?, ?)
            """, (user_id, session_token, expires_at))
            conn.commit()
        
        return session_token
    
    def validate_session(self, session_token):
        """Check if session is valid and return user info"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT u.id, u.username, u.role, s.expires_at
                FROM sessions s
                JOIN users u ON s.user_id = u.id
                WHERE s.session_token = ?
            """, (session_token,))
            
            result = cursor.fetchone()
            
            if result:
                expires_at = datetime.fromisoformat(result['expires_at'])
                if datetime.now() < expires_at:
                    return {
                        'id': result['id'],
                        'username': result['username'],
                        'role': result['role']
                    }
        
        return None
    
    def logout(self, session_token):
        """Delete session (logout)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM sessions
                WHERE session_token = ?
            """, (session_token,))
            conn.commit()
    
    def save_recipe(self, user_id, recipe_name, ingredients, portion_size, total_weight):
        """Save a recipe to history"""
        import json
        ingredients_json = json.dumps(ingredients)
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO recipe_history 
                (user_id, recipe_name, ingredients, portion_size, total_weight)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, recipe_name, ingredients_json, portion_size, total_weight))
            conn.commit()
            return cursor.lastrowid
    
    def get_user_recipes(self, user_id, limit=50):
        """Get recipe history for a user"""
        import json
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, recipe_name, ingredients, portion_size, total_weight, created_at
                FROM recipe_history
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (user_id, limit))
            
            recipes = []
            for row in cursor.fetchall():
                recipes.append({
                    'id': row['id'],
                    'recipe_name': row['recipe_name'],
                    'ingredients': json.loads(row['ingredients']),
                    'portion_size': row['portion_size'],
                    'total_weight': row['total_weight'],
                    'created_at': row['created_at']
                })
            
            return recipes
    
    def get_all_users(self):
        """Get all users (admin only)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, username, role, created_at, last_login
                FROM users
                ORDER BY created_at DESC
            """)
            
            return [dict(row) for row in cursor.fetchall()]
    
    def change_password(self, user_id, new_password):
        """Change user password"""
        password_hash = self._hash_password(new_password)
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE users
                SET password_hash = ?
                WHERE id = ?
            """, (password_hash, user_id))
            conn.commit()
            return cursor.rowcount > 0
    
    def delete_user(self, user_id):
        """Delete a user (admin only)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # Delete user's sessions
            cursor.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
            # Delete user's recipes
            cursor.execute("DELETE FROM recipe_history WHERE user_id = ?", (user_id,))
            # Delete user
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def get_all_recipes(self, limit=None):
        """Get all recipes from all users (admin only)"""
        import json
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = """
                SELECT 
                    rh.id, rh.user_id, rh.recipe_name, rh.ingredients, 
                    rh.portion_size, rh.total_weight, rh.created_at,
                    u.username
                FROM recipe_history rh
                JOIN users u ON rh.user_id = u.id
                ORDER BY rh.created_at DESC
            """
            if limit:
                query += f" LIMIT {limit}"
            
            cursor.execute(query)
            
            recipes = []
            for row in cursor.fetchall():
                recipes.append({
                    'id': row['id'],
                    'user_id': row['user_id'],
                    'username': row['username'],
                    'recipe_name': row['recipe_name'],
                    'ingredients': json.loads(row['ingredients']),
                    'portion_size': row['portion_size'],
                    'total_weight': row['total_weight'],
                    'created_at': row['created_at']
                })
            
            return recipes
    
    def get_recipe_stats(self):
        """Get statistics about recipes (admin only)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    u.id,
                    u.username,
                    u.role,
                    COUNT(rh.id) as recipe_count,
                    MAX(rh.created_at) as last_recipe_date
                FROM users u
                LEFT JOIN recipe_history rh ON u.id = rh.user_id
                GROUP BY u.id, u.username, u.role
                ORDER BY recipe_count DESC
            """)
            
            return [dict(row) for row in cursor.fetchall()]
    
    def delete_recipe(self, recipe_id):
        """Delete a specific recipe (admin only)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM recipe_history WHERE id = ?", (recipe_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def clear_user_recipes(self, user_id):
        """Clear all recipes for a specific user (admin only)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM recipe_history WHERE user_id = ?", (user_id,))
            conn.commit()
            return cursor.rowcount
    
    def clear_all_recipes(self):
        """Clear all recipes from all users (admin only)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM recipe_history")
            conn.commit()
            return cursor.rowcount

"""
setup_database.py

Complete database initialization script.
Creates SQLite database from CSV + authentication system from scratch.
Run this to initialize or reset the entire database.
"""

import sqlite3
import pandas as pd
import os
import hashlib

def create_database(csv_path='taco_data.csv', db_path='../data/taco_database.db'):
    """
    Creates complete database if it doesn't exist:
    1. Alimentos table from CSV
    2. Authentication tables (users, sessions, recipe_history)
    3. Default admin and user accounts
    
    If database already exists, skips creation to preserve data.
    """
    
    # Check if CSV exists
    if not os.path.exists(csv_path):
        print(f"❌ ERROR: CSV file '{csv_path}' not found!")
        return False
    
    # Check if database already exists
    if os.path.exists(db_path):
        print(f"✅ Database already exists at {db_path}")
        print(f"⏭️  Skipping database creation to preserve existing data")
        print(f"📋 If you need to reset the database, delete: {db_path}")
        return True
    
    print("=" * 60)
    print("STEP 1: Creating Database and Loading Food Data")
    print("=" * 60)
    
    # Load CSV
    print(f"📂 Loading CSV from {csv_path}...")
    df = pd.read_csv(csv_path, sep=';', decimal='.')
    
    # Validate CSV has required columns
    if 'Descricao_dos_alimentos' not in df.columns:
        print(f"❌ ERROR: CSV file is missing 'Descricao_dos_alimentos' column")
        print(f"📋 Available columns: {list(df.columns)}")
        return False
    
    if len(df) == 0:
        print(f"❌ ERROR: CSV file is empty")
        return False
    
    # Clean data
    df['Descricao_dos_alimentos'] = df['Descricao_dos_alimentos'].str.strip()
    df.fillna('NA', inplace=True)
    
    print(f"✅ Loaded {len(df)} food items from CSV")
    
    # Create/Connect to SQLite database
    print(f"🗄️  Creating database at {db_path}...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Write DataFrame to SQL table
    df.to_sql('alimentos', conn, if_exists='replace', index=False)
    
    # Create index for faster searches
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_descricao 
        ON alimentos(Descricao_dos_alimentos)
    """)
    
    print(f"✅ Food database created successfully!")
    print(f"📊 Table 'alimentos' created with {len(df)} rows")
    
    print("\n" + "=" * 60)
    print("STEP 2: Creating Authentication System")
    print("=" * 60)
    
    # Create users table
    print("👥 Creating users table...")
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
    
    # Create sessions table
    print("🔑 Creating sessions table...")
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
    
    # Create recipe_history table
    print("📚 Creating recipe_history table...")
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
    
    print("✅ Authentication tables created successfully!")
    
    print("\n" + "=" * 60)
    print("STEP 3: Creating Default Users")
    print("=" * 60)
    
    # Hash password function
    def hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    # Create admin user
    cursor.execute("""
        INSERT INTO users (username, password_hash, role)
        VALUES (?, ?, ?)
    """, ('admin', hash_password('R0tuL4b2026'), 'admin'))
    print("✅ Admin user created (username: admin, password: R0tuL4b2026)")
    
    # Create demo user
    cursor.execute("""
        INSERT INTO users (username, password_hash, role)
        VALUES (?, ?, ?)
    """, ('user', hash_password('Us3r2026'), 'user'))
    print("✅ Demo user created (username: user, password: Us3r2026)")
    
    # Commit and close
    conn.commit()
    conn.close()
    
    print("\n" + "=" * 60)
    print("✅ DATABASE SETUP COMPLETE!")
    print("=" * 60)
    
    return True

if __name__ == '__main__':
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, 'taco_data.csv')
    
    # Use persistent data directory
    db_path = os.path.join(script_dir, '..', 'data', 'taco_database.db')
    
    # Ensure data directory exists
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 15 + "NUTRIGUIDE DATABASE SETUP" + " " * 18 + "║")
    print("╚" + "═" * 58 + "╝")
    print()
    
    success = create_database(csv_path, db_path)
    
    if success:
        print("\n" + "╔" + "═" * 58 + "╗")
        print("║" + " " * 10 + "🎉 SETUP COMPLETED SUCCESSFULLY! 🎉" + " " * 11 + "║")
        print("╚" + "═" * 58 + "╝")
        print()
        print("📊 Database contains:")
        print(f"   ✓ Food ingredients table (alimentos)")
        print(f"   ✓ User management system")
        print(f"   ✓ Recipe history tracking")
        print(f"   ✓ Session management")
        print()
        print("🔐 Default Login Credentials:")
        print("   ┌─────────────────────────────────────┐")
        print("   │ 🔧 ADMIN                            │")
        print("   │    Username: admin                  │")
        print("   │    Password: admin123               │")
        print("   ├─────────────────────────────────────┤")
        print("   │ 👤 USER                             │")
        print("   │    Username: user                   │")
        print("   │    Password: user123                │")
        print("   └─────────────────────────────────────┘")
        print()
        print("⚠️  SECURITY WARNING:")
        print("   Change these default passwords in production!")
        print()
        print("🚀 Next Steps:")
        print("   1. Run: streamlit run app_streamlit.py")
        print("   2. Access: http://localhost:8501")
        print("   3. Login with credentials above")
        print()
        print("═" * 60)
    else:
        print("\n" + "═" * 60)
        print("❌ SETUP FAILED")
        print("═" * 60)
        print("\nPlease check the error messages above and:")
        print("  • Ensure taco_data.csv exists in the src folder")
        print("  • Check file permissions")
        print("  • Verify CSV format is correct")
        print("═" * 60)

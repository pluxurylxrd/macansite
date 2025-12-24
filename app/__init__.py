from flask import Flask, request, redirect, url_for, session
import sqlite3
import os

def create_app():
    app = Flask(__name__)
    app.secret_key = 'super_secret_key'

    db_path = os.path.join(os.path.dirname(__file__), '../database.db')
    
    if not os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        with open(os.path.join(os.path.dirname(__file__), '../init_db.sql')) as f:
            conn.executescript(f.read())
        conn.commit()
        conn.close()
    else:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='user_profiles'")
        if not cur.fetchone():
            cur.execute("""
                CREATE TABLE user_profiles (
                    user_id INTEGER PRIMARY KEY,
                    full_name TEXT,
                    bio TEXT,
                    avatar TEXT,
                    birth_date DATE,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)
            conn.commit()
        
        cur.execute("PRAGMA table_info(users)")
        columns = [col[1] for col in cur.fetchall()]
        
        if 'pray_count' not in columns:
            cur.execute("ALTER TABLE users ADD COLUMN pray_count INTEGER DEFAULT 0")
            conn.commit()
        
        cur.execute("""
            SELECT u.id 
            FROM users u 
            LEFT JOIN user_profiles p ON u.id = p.user_id 
            WHERE p.user_id IS NULL
        """)
        users_without_profile = cur.fetchall()
        
        if users_without_profile:
            for user in users_without_profile:
                cur.execute("INSERT INTO user_profiles (user_id) VALUES (?)", (user[0],))
            conn.commit()
        
        conn.close()
    
    @app.before_request
    def require_captcha():
        if request.path.startswith('/captcha') or request.path.startswith('/static') or request.path == '/no-love':
            return
    
        if not session.get('captcha_passed'):
            return redirect(url_for('captcha.captcha'))
    
    from .routes.main import main_bp
    from .routes.auth import auth_bp
    from .routes.post import post_bp
    from .routes.user import user_bp
    from .routes.pray import pray_bp
    from .routes.top import top_bp
    from .routes.captcha import captcha_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(post_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(pray_bp)
    app.register_blueprint(top_bp)
    app.register_blueprint(captcha_bp)

    return app

def get_db():
    db_path = os.path.join(os.path.dirname(__file__), '../database.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    
    conn.execute("PRAGMA foreign_keys = ON")
    
    return conn
from app import get_db
import os
from werkzeug.utils import secure_filename
from flask import current_app

def get_user_profile(user_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM user_profiles WHERE user_id = ?", (user_id,))
    profile = cur.fetchone()
    conn.close()
    return profile

def create_user_profile(user_id):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO user_profiles (user_id) VALUES (?)", (user_id,))
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()

def update_user_profile(user_id, full_name=None, bio=None, birth_date=None, avatar_file=None):
    avatar_filename = None
    
    if avatar_file and avatar_file.filename:
        old_profile = get_user_profile(user_id)
        if old_profile and old_profile['avatar']:
            old_path = os.path.join(current_app.root_path, 'static', 'avatars', old_profile['avatar'])
            if os.path.exists(old_path):
                os.remove(old_path)
        
        avatar_filename = secure_filename(avatar_file.filename)
        avatars_folder = os.path.join(current_app.root_path, 'static', 'avatars')
        os.makedirs(avatars_folder, exist_ok=True)
        
        filepath = os.path.join(avatars_folder, avatar_filename)
        avatar_file.save(filepath)
    
    conn = get_db()
    cur = conn.cursor()
    
    cur.execute("SELECT * FROM user_profiles WHERE user_id = ?", (user_id,))
    existing_profile = cur.fetchone()
    
    if existing_profile:
        updates = []
        values = []
        
        if full_name is not None:
            updates.append("full_name = ?")
            values.append(full_name.strip() if full_name.strip() else None)
        
        if bio is not None:
            updates.append("bio = ?")
            values.append(bio.strip() if bio.strip() else None)
        
        if birth_date is not None:
            updates.append("birth_date = ?")
            values.append(birth_date if birth_date and birth_date.strip() else None)
        
        if avatar_filename is not None:
            updates.append("avatar = ?")
            values.append(avatar_filename)
        
        if updates:
            values.append(user_id)
            query = f"UPDATE user_profiles SET {', '.join(updates)}, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?"
            cur.execute(query, values)
    else:
        query = """
            INSERT INTO user_profiles (user_id, full_name, bio, birth_date, avatar) 
            VALUES (?, ?, ?, ?, ?)
        """
        cur.execute(query, (
            user_id,
            full_name.strip() if full_name and full_name.strip() else None,
            bio.strip() if bio and bio.strip() else None,
            birth_date if birth_date and birth_date.strip() else None,
            avatar_filename
        ))
    
    conn.commit()
    conn.close()
    return True

def get_user_with_profile(user_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            u.id, u.username, u.role, u.pray_count,
            p.full_name, p.bio, p.avatar, p.birth_date,
            p.created_at as profile_created,
            p.updated_at as profile_updated
        FROM users u
        LEFT JOIN user_profiles p ON u.id = p.user_id
        WHERE u.id = ?
    """, (user_id,))
    result = cur.fetchone()
    conn.close()
    
    if result and result['full_name'] is None and result['bio'] is None and result['avatar'] is None:
        create_user_profile(user_id)
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                u.id, u.username, u.role, u.pray_count,
                p.full_name, p.bio, p.avatar, p.birth_date,
                p.created_at as profile_created,
                p.updated_at as profile_updated
            FROM users u
            LEFT JOIN user_profiles p ON u.id = p.user_id
            WHERE u.id = ?
        """, (user_id,))
        result = cur.fetchone()
        conn.close()
    
    return result

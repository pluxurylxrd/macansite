from app import get_db

def get_user_by_id(user_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cur.fetchone()
    conn.close()
    return user

def get_user_by_username(username):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cur.fetchone()
    conn.close()
    return user

def create_user(username, password, role='regular'):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                    (username, password, role))
        conn.commit()
        user_id = cur.lastrowid
        return user_id
    except:
        return None
    finally:
        conn.close()

def update_user(user_id, username=None, password=None):
    conn = get_db()
    cur = conn.cursor()
    fields = []
    values = []
    if username:
        fields.append("username = ?")
        values.append(username)
    if password:
        fields.append("password = ?")
        values.append(password)
    if fields:
        values.append(user_id)
        cur.execute(f"UPDATE users SET {', '.join(fields)} WHERE id = ?", values)
        conn.commit()
    conn.close()

def increment_pray_count(user_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE users SET pray_count = pray_count + 1 WHERE id = ?", (user_id,))
    conn.commit()
    cur.execute("SELECT pray_count FROM users WHERE id = ?", (user_id,))
    count = cur.fetchone()['pray_count']
    conn.close()
    return count

def get_user_pray_count(user_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT pray_count FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return row['pray_count'] if row else 0

def get_top_prayers(limit=10):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT username, pray_count
        FROM users
        WHERE pray_count > 0
        ORDER BY pray_count DESC
        LIMIT ?
    """, (limit,))
    top = cur.fetchall()
    conn.close()
    return top


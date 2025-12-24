from app import get_db

def get_comments_by_post(post_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT c.*, u.username FROM comments c
        JOIN users u ON c.author_id = u.id
        WHERE post_id = ? ORDER BY c.created_at DESC
    """, (post_id,))
    comments = cur.fetchall()
    conn.close()
    return comments

def create_comment(content, post_id, author_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO comments (content, post_id, author_id) VALUES (?, ?, ?)", (content, post_id, author_id))
    conn.commit()
    conn.close()
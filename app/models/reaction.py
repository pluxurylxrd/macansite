from app import get_db

REACTIONS = ['❤️', '🙏🏻', '💩', '🤯', '🤡', '😍']

def get_user_reaction(user_id, post_id):
    if not user_id:
        return None
    conn = get_db()
    cur = conn.execute("SELECT emoji FROM reactions WHERE user_id = ? AND post_id = ?", (user_id, post_id))
    reaction = cur.fetchone()
    conn.close()
    return reaction['emoji'] if reaction else None

def toggle_reaction(user_id, post_id, emoji):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT emoji FROM reactions WHERE user_id = ? and post_id = ?", (user_id, post_id))
    existing = cur.fetchone()

    if existing and existing['emoji'] == emoji:
        cur.execute("DELETE FROM reactions WHERE user_id = ? AND post_id = ?", (user_id, post_id))
    elif existing:
        cur.execute("UPDATE reactions SET emoji = ? WHERE user_id = ? AND post_id = ?", (emoji, user_id, post_id))
    else:
        cur.execute("INSERT INTO reactions (user_id, post_id, emoji) VALUES (?, ?, ?)", (user_id, post_id, emoji))

    conn.commit()
    conn.close()

def get_reactions_count(post_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT emoji, COUNT(*) as count
        FROM reactions
        WHERE post_id = ?
        GROUP BY emoji
        ORDER BY count desc
    """, (post_id,))
    results = cur.fetchall()
    conn.close()
    return {row['emoji']: row['count'] for row in results}
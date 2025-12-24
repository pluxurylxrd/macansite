from app import get_db
import os
from werkzeug.utils import secure_filename
from flask import current_app

def get_all_posts():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.*, u.username
        FROM posts p JOIN users u ON p.author_id = u.id
        ORDER BY p.created_at DESC
    """)
    posts = cur.fetchall()
    conn.close()
    return posts

def get_post_by_id(post_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT p.*, u.username FROM posts p JOIN users u ON p.author_id = u.id WHERE p.id = ?", (post_id,))
    post = cur.fetchone()
    conn.close()
    return post

def create_post(title, content, author_id, image_file=None):
    filename = None
    if image_file and image_file.filename:
        filename = secure_filename(image_file.filename)
        image_file.save(os.path.join(current_app.root_path, 'static', 'uploads', filename))
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO posts (title, content, image, author_id) VALUES (?, ?, ?, ?)",
                (title, content, filename, author_id))
    conn.commit()
    post_id = cur.lastrowid
    conn.close()
    return post_id

def update_post(post_id, title, content, image_file=None):
    post = get_post_by_id(post_id)
    filename = post['image']

    if image_file and image_file.filename:
        if filename:
            old_path = os.path.join(current_app.root_path, 'static', 'uploads', filename)
            if os.path.exists(old_path):
                os.remove(old_path)
        filename = secure_filename(image_file.filename)
        image_file.save(os.path.join(current_app.root_path, 'static', 'uploads', filename))
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE posts SET title = ?, content = ?, image = ? WHERE id = ?",
                (title, content, filename, post_id))
    conn.commit()
    conn.close()

def delete_post(post_id):
    post = get_post_by_id(post_id)
    if post and post['image']:
        image_path = os.path.join(current_app.root_path, 'static', 'uploads', post['image'])
        if os.path.exists(image_path):
            os.remove(image_path)

    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    conn.commit()
    conn.close()

def get_posts_by_author(author_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.*, u.username
        FROM posts p JOIN users u ON p.author_id = u.id
        WHERE p.author_id = ?
        ORDER BY p.created_at DESC
    """, (author_id,))
    posts = cur.fetchall()
    conn.close()
    return posts
from flask import Blueprint, render_template
from app.models.post import get_all_posts
from app.models.user import get_top_prayers

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    posts = get_all_posts()
    top_prayers = get_top_prayers(10)
    return render_template('index.html', posts=posts, top_prayers=top_prayers)
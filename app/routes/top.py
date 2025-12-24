from flask import Blueprint, render_template
from app.models.user import get_top_prayers

top_bp = Blueprint('top', __name__, url_prefix='/top')

@top_bp.route('/')
def top_page():
    top_prayers = get_top_prayers(10)
    return render_template('top/top.html', top_prayers=top_prayers)
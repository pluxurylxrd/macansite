from flask import Blueprint, render_template, jsonify, session, flash, redirect, url_for
from app.models.user import increment_pray_count, get_user_pray_count, get_top_prayers

pray_bp = Blueprint('pray', __name__, url_prefix='/pray')

@pray_bp.route('/')
def pray_page():
    if not session.get('user_id'):
        flash('Войдите, чтобы помолиться за макана 🙏')
        return redirect(url_for('auth.login'))

    user_count = get_user_pray_count(session['user_id'])
    top_prayers = get_top_prayers(10)

    return render_template('pray/pray.html', user_count=user_count, top_prayers=top_prayers)

@pray_bp.route('/click', methods=['POST'])
def pray_click():
    if not session.get('user_id'):
        return jsonify({'error': 'login required'}), 401
    
    new_count = increment_pray_count(session['user_id'])
    return jsonify({'user_count': new_count})
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from app.models.post import get_post_by_id, create_post, update_post, delete_post
from app.models.comment import get_comments_by_post, create_comment
from app.models.reaction import toggle_reaction, get_reactions_count, get_user_reaction, REACTIONS
from app.services.post_service import can_edit_or_delete

post_bp = Blueprint('post', __name__, url_prefix='/post')

@post_bp.route('/<int:post_id>')
def view(post_id):
    post = get_post_by_id(post_id)
    if not post:
        flash('Пост не найден')
        return redirect(url_for('main.index'))
    
    comments = get_comments_by_post(post_id)

    user_reaction = get_user_reaction(session.get('user_id'), post_id)
    reactions_count = get_reactions_count(post_id)

    current_user = {'id': session.get('user_id'), 'role': session.get('role')} if session.get('user_id') else None
    can_edit = can_edit_or_delete(post, current_user)

    return render_template('post/view.html',
                        post=post,
                        comments=comments,
                        user_reaction=user_reaction,
                        reactions_count=reactions_count,
                        reactions=REACTIONS,
                        can_edit=can_edit)

@post_bp.route('/create', methods=['GET', 'POST'])
def create():
    if session.get('role') not in ['editor', 'moderator']:
        flash('Нет прав')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        image_file = request.files.get('image')

        if title and content:
            create_post(title, content, session['user_id'], image_file)
            flash('Пост создан')
            return redirect(url_for('main.index'))
        
    return render_template('post/create.html')

@post_bp.route('/edit/<int:post_id>', methods=['GET', 'POST'])
def edit(post_id):
    post = get_post_by_id(post_id)
    current_user = {'id': session.get('user_id'), 'role': session.get('role')}
    if not can_edit_or_delete(post, current_user):
        flash('Нет прав')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        image_file = request.files.get('image')

        update_post(post_id, title, content, image_file)
        flash('Пост обновлен')
        return redirect(url_for('post.view', post_id=post_id))
    
    return render_template('post/edit.html', post=post)

@post_bp.route('/delete/<int:post_id>')
def delete(post_id):
    post = get_post_by_id(post_id)
    current_user = {'id': session.get('user_id'), 'role': session.get('role')} if session.get('user_id') else None
    if can_edit_or_delete(post, current_user):
        delete_post(post_id)
        flash('Пост удален')
    return redirect(url_for('main.index'))

@post_bp.route('/comment/<int:post_id>', methods=['POST'])
def comment(post_id):
    if not session.get('user_id'):
        return redirect(url_for('auth.login'))
    content = request.form['content']
    if content:
        create_comment(content, post_id, session['user_id'])
    return redirect(url_for('post.view', post_id=post_id))

@post_bp.route('/reaction/<int:post_id>', methods=['POST'])
def reaction(post_id):
    if not session.get('user_id'):
        return jsonify({'error': 'login required'}), 401
    
    emoji = request.json.get('emoji')
    if emoji not in REACTIONS:
        return jsonify({'error': 'invalid emoji'}), 400
    
    toggle_reaction(session['user_id'], post_id, emoji)

    reactions_count = get_reactions_count(post_id)
    return jsonify({
        'reactions': reactions_count,
        'user_reaction': get_user_reaction(session['user_id'], post_id)
    })


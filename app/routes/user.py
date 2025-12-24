from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.models.user import update_user
from app.models.post import get_posts_by_author
from app.models.profile import get_user_with_profile, update_user_profile

user_bp = Blueprint('user', __name__, url_prefix='/user')

@user_bp.route('/profile')
def profile_view():
    if not session.get('user_id'):
        flash('Войдите в аккаунт')
        return redirect(url_for('auth.login'))
    
    user = get_user_with_profile(session['user_id'])
    
    if not user:
        flash('Пользователь не найден')
        session.clear()
        return redirect(url_for('auth.login'))
    
    posts = []
    if session['role'] in ['editor', 'moderator']:
        posts = get_posts_by_author(session['user_id'])
    
    return render_template('user/profile_view.html', user=user, posts=posts)

@user_bp.route('/profile/edit', methods=['GET', 'POST'])
def profile_edit():
    if not session.get('user_id'):
        flash('Войдите в аккаунт')
        return redirect(url_for('auth.login'))

    user = get_user_with_profile(session['user_id'])

    if request.method == 'POST':
        password = request.form.get('password')
        
        full_name = request.form.get('full_name', '').strip()
        bio = request.form.get('bio', '').strip()
        birth_date = request.form.get('birth_date')
        avatar_file = request.files.get('avatar')
        
        if password:
            update_user(session['user_id'], password=password)
        
        success = update_user_profile(
            session['user_id'],
            full_name=full_name or None,
            bio=bio or None,
            birth_date=birth_date if birth_date and birth_date.strip() else None,
            avatar_file=avatar_file if avatar_file and avatar_file.filename else None
        )
        
        if success:
            flash('Профиль успешно обновлен', 'success')
            user = get_user_with_profile(session['user_id'])
            return redirect(url_for('user.profile_view'))
        else:
            flash('Ошибка при обновлении профиля', 'danger')
    
    return render_template('user/profile_edit.html', user=user)

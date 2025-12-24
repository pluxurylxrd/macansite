from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.services.auth_service import register_user, login_user

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = login_user(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash('Успешный вход')
            return redirect(url_for('main.index'))
        flash('Неверные учетные данные')
    return render_template('user/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        if register_user(username, password, role):
            flash('Регистрация успешна, можете входить')
            return redirect(url_for('auth.login'))
        flash('Никнейм занят')
    return render_template('user/register.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Вы вышли')
    return redirect(url_for('main.index'))
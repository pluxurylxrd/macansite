from flask import Blueprint, render_template, request, redirect, url_for, session

captcha_bp = Blueprint('captcha', __name__)

@captcha_bp.route('/captcha', methods=['GET', 'POST'])
def captcha():
    if request.method == 'POST':
        answer = request.form.get('answer')
        if answer == 'yes':
            session['captcha_passed'] = True
            return redirect(url_for('main.index'))
        if answer == 'no':
            session['captcha_passed'] = True
            return redirect(url_for('captcha.no_love'))
    
    return render_template('captcha/captcha.html')

@captcha_bp.route('/no_love')
def no_love():
    return render_template('captcha/no_love.html')
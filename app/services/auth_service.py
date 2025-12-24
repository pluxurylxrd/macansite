from app.models.user import get_user_by_username, create_user

def register_user(username, password, role):
    if get_user_by_username(username):
        return None
    
    user_id = create_user(username, password, role)
    return user_id

def login_user(username, password):
    user = get_user_by_username(username)
    if user and user['password'] == password:
        return dict(user)
    return None
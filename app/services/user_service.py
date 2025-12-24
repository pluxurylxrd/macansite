from app.models.user import update_user

def update_profile(user_id, **kwargs):
    update_user(user_id, **kwargs)
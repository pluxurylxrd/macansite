from app.models.post import get_post_by_id

def can_edit_or_delete(post, current_user):
    if not current_user:
        return False
    if current_user['role'] == 'moderator':
        return True
    if current_user['role'] == 'editor' and post['author_id'] == current_user['id']:
        return True
    return False

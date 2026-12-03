from functools import wraps

from flask import g
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from models import User, db
from utils.errors import ApiError


def _load_current_user():
    verify_jwt_in_request()
    try:
        user_id = int(get_jwt_identity())
    except (TypeError, ValueError):
        raise ApiError(401, 'Token 无效，请重新登录')
    user = db.session.get(User, user_id)
    if user is None:
        raise ApiError(401, '登录状态已失效，请重新登录')
    return user


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        g.current_user = _load_current_user()
        return fn(*args, **kwargs)
    return wrapper


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = _load_current_user()
        if not user.is_admin:
            raise ApiError(403, '无管理员权限')
        g.current_user = user
        return fn(*args, **kwargs)
    return wrapper

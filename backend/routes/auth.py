from flask import Blueprint, g, request
from flask_jwt_extended import create_access_token
from werkzeug.security import check_password_hash, generate_password_hash

from models import User, WalletTransaction, db
from services.payment import fen_to_yuan, write_transaction
from utils.auth import login_required
from utils.errors import ApiError, ok

bp = Blueprint('auth', __name__, url_prefix='/api/auth')


def user_public(user):
    return {
        'id': user.id,
        'username': user.username,
        'nickname': user.nickname,
        'avatar': user.avatar or '',
        'phone': user.phone or '',
        'balance': fen_to_yuan(user.balance),
        'frozen': fen_to_yuan(user.frozen),
        'credit': user.credit,
        'is_admin': bool(user.is_admin),
    }


@bp.post('/register')
def register():
    data = request.get_json(silent=True) or {}
    username = str(data.get('username') or '').strip()
    password = str(data.get('password') or '')
    if not username or not password:
        raise ApiError(400, '用户名和密码不能为空')
    if len(username) > 50 or len(password) > 128:
        raise ApiError(400, '用户名或密码过长')
    if len(password) < 6:
        raise ApiError(400, '密码至少 6 位')
    if User.query.filter_by(username=username).first():
        raise ApiError(400, '用户名已存在')

    nickname = str(data.get('nickname') or '').strip() or username
    phone = str(data.get('phone') or '').strip() or None

    with write_transaction():
        user = User(
            username=username,
            password_hash=generate_password_hash(password),
            nickname=nickname,
            phone=phone,
            avatar='',
            balance=10000,
            frozen=0,
            credit=100,
            is_admin=0,
        )
        db.session.add(user)
        db.session.flush()
        db.session.add(WalletTransaction(
            user_id=user.id, type='recharge', amount=10000,
            remark='注册赠送 100 元', task_id=None,
        ))

    token = create_access_token(identity=str(user.id))
    return ok({
        'user_id': user.id,
        'username': user.username,
        'nickname': user.nickname,
        'balance': fen_to_yuan(user.balance),
        'token': token,
        'user': user_public(user),
    })


@bp.post('/login')
def login():
    data = request.get_json(silent=True) or {}
    username = str(data.get('username') or '').strip()
    password = str(data.get('password') or '')
    if not username or not password:
        raise ApiError(400, '用户名和密码不能为空')
    user = User.query.filter_by(username=username).first()
    if user is None:
        raise ApiError(400, '用户不存在')
    if not check_password_hash(user.password_hash, password):
        raise ApiError(400, '密码错误')
    token = create_access_token(identity=str(user.id))
    return ok({'token': token, 'user': user_public(user)})


@bp.get('/me')
@login_required
def me():
    return ok(user_public(g.current_user))


@bp.put('/password')
@login_required
def change_password():
    data = request.get_json(silent=True) or {}
    old_password = str(data.get('old_password') or '')
    new_password = str(data.get('new_password') or '')
    if not old_password or not new_password:
        raise ApiError(400, '请填写旧密码和新密码')
    if len(new_password) < 6:
        raise ApiError(400, '新密码至少 6 位')
    if not check_password_hash(g.current_user.password_hash, old_password):
        raise ApiError(400, '旧密码错误')
    with write_transaction():
        g.current_user.password_hash = generate_password_hash(new_password)
    return ok({'message': '修改成功'}, '修改成功')


@bp.put('/profile')
@login_required
def update_profile():
    """用户补充要求：修改昵称、手机号、头像。"""
    data = request.get_json(silent=True) or {}
    user = g.current_user
    if 'nickname' in data:
        nickname = str(data.get('nickname') or '').strip()
        if not nickname or len(nickname) > 50:
            raise ApiError(400, '昵称不能为空且不能超过 50 字')
        user.nickname = nickname
    if 'phone' in data:
        phone = str(data.get('phone') or '').strip() or None
        if phone and len(phone) > 20:
            raise ApiError(400, '手机号过长')
        user.phone = phone
    if 'avatar' in data:
        avatar = str(data.get('avatar') or '').strip()
        if len(avatar) > 255:
            raise ApiError(400, '头像地址过长')
        user.avatar = avatar
    with write_transaction():
        pass
    return ok(user_public(user), '修改成功')

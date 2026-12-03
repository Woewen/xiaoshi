from flask import Blueprint, g, request

from models import Comment, Favorite, Task, User, db
from routes.tasks import task_dict
from services.payment import write_transaction
from utils.auth import login_required
from utils.errors import ApiError, ok

bp = Blueprint('social', __name__, url_prefix='/api')


def comment_dict(comment):
    user = db.session.get(User, comment.user_id)
    return {
        'id': comment.id,
        'task_id': comment.task_id,
        'user_id': comment.user_id,
        'user': {'id': user.id, 'nickname': user.nickname, 'avatar': user.avatar or ''} if user else None,
        'content': comment.content,
        'created_at': comment.created_at.strftime('%Y-%m-%d %H:%M') if comment.created_at else '',
    }


@bp.post('/tasks/<int:task_id>/favorite')
@login_required
def favorite(task_id):
    if db.session.get(Task, task_id) is None:
        raise ApiError(404, '任务不存在')
    if Favorite.query.filter_by(user_id=g.current_user.id, task_id=task_id).first():
        return ok({'favorited': True}, '已收藏')
    with write_transaction():
        db.session.add(Favorite(user_id=g.current_user.id, task_id=task_id))
    return ok({'favorited': True}, '收藏成功')


@bp.delete('/tasks/<int:task_id>/favorite')
@login_required
def unfavorite(task_id):
    item = Favorite.query.filter_by(user_id=g.current_user.id, task_id=task_id).first()
    if item:
        with write_transaction():
            db.session.delete(item)
    return ok({'favorited': False}, '已取消收藏')


@bp.get('/favorites')
@login_required
def my_favorites():
    query = Favorite.query.filter(Favorite.user_id == g.current_user.id)
    try:
        page = int(request.args.get('page', 1))
        size = int(request.args.get('size', 10))
    except (TypeError, ValueError):
        raise ApiError(400, '分页参数错误')
    page, size = max(page, 1), min(max(size, 1), 50)
    total = query.count()
    items = query.order_by(Favorite.created_at.desc(), Favorite.id.desc()) \
        .offset((page - 1) * size).limit(size).all()
    tasks = [db.session.get(Task, item.task_id) for item in items]
    return ok({'total': total, 'list': [task_dict(task) for task in tasks if task]})


@bp.post('/tasks/<int:task_id>/comments')
@login_required
def create_comment(task_id):
    if db.session.get(Task, task_id) is None:
        raise ApiError(404, '任务不存在')
    content = str((request.get_json(silent=True) or {}).get('content') or '').strip()
    if not content or len(content) > 500:
        raise ApiError(400, '留言内容不能为空且不能超过 500 字')
    with write_transaction():
        comment = Comment(task_id=task_id, user_id=g.current_user.id, content=content)
        db.session.add(comment)
    return ok(comment_dict(comment), '留言成功')


@bp.get('/tasks/<int:task_id>/comments')
def task_comments(task_id):
    if db.session.get(Task, task_id) is None:
        raise ApiError(404, '任务不存在')
    query = Comment.query.filter(Comment.task_id == task_id)
    try:
        page = int(request.args.get('page', 1))
        size = int(request.args.get('size', 50))
    except (TypeError, ValueError):
        raise ApiError(400, '分页参数错误')
    page, size = max(page, 1), min(max(size, 1), 50)
    total = query.count()
    items = query.order_by(Comment.created_at.asc(), Comment.id.asc()) \
        .offset((page - 1) * size).limit(size).all()
    return ok({'total': total, 'list': [comment_dict(item) for item in items]})

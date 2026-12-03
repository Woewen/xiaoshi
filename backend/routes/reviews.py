from flask import Blueprint, g, request

from models import Review, Task, User, db
from services.payment import write_transaction
from utils.auth import login_required
from utils.errors import ApiError, ok

bp = Blueprint('reviews', __name__, url_prefix='/api')


def review_dict(review):
    reviewer = db.session.get(User, review.reviewer_id)
    return {
        'id': review.id,
        'task_id': review.task_id,
        'reviewer_id': review.reviewer_id,
        'reviewer': {'id': reviewer.id, 'nickname': reviewer.nickname} if reviewer else None,
        'reviewee_id': review.reviewee_id,
        'stars': review.stars,
        'content': review.content or '',
        'created_at': review.created_at.strftime('%Y-%m-%d %H:%M') if review.created_at else '',
    }


@bp.post('/tasks/<int:task_id>/reviews')
@login_required
def create_review(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        raise ApiError(404, '任务不存在')
    if task.status != 'completed':
        raise ApiError(409, '状态不正确，任务完成后才能评价')
    if g.current_user.id not in (task.publisher_id, task.accepter_id):
        raise ApiError(403, '无权评价此任务')
    data = request.get_json(silent=True) or {}
    try:
        to_user_id = int(data.get('to_user_id'))
        stars = int(data.get('stars'))
    except (TypeError, ValueError):
        raise ApiError(400, '被评价人或星级格式错误')
    if to_user_id not in (task.publisher_id, task.accepter_id) or to_user_id == g.current_user.id:
        raise ApiError(400, '被评价人必须是任务的另一方')
    if stars < 1 or stars > 5:
        raise ApiError(400, '星级必须是 1 到 5')
    content = str(data.get('content') or '').strip()[:500]
    if Review.query.filter_by(task_id=task_id, reviewer_id=g.current_user.id).first():
        raise ApiError(409, '已评价过')
    with write_transaction():
        review = Review(
            task_id=task_id, reviewer_id=g.current_user.id,
            reviewee_id=to_user_id, stars=stars, content=content,
        )
        db.session.add(review)
    return ok(review_dict(review), '评价成功')


@bp.get('/tasks/<int:task_id>/reviews')
def task_reviews(task_id):
    if db.session.get(Task, task_id) is None:
        raise ApiError(404, '任务不存在')
    query = Review.query.filter(Review.task_id == task_id)
    try:
        page = int(request.args.get('page', 1))
        size = int(request.args.get('size', 20))
    except (TypeError, ValueError):
        raise ApiError(400, '分页参数错误')
    page, size = max(page, 1), min(max(size, 1), 50)
    total = query.count()
    items = query.order_by(Review.created_at.asc(), Review.id.asc()) \
        .offset((page - 1) * size).limit(size).all()
    return ok({'total': total, 'list': [review_dict(item) for item in items]})


@bp.get('/users/<int:user_id>/reviews')
def user_reviews(user_id):
    if db.session.get(User, user_id) is None:
        raise ApiError(404, '用户不存在')
    query = Review.query.filter(Review.reviewee_id == user_id)
    try:
        page = int(request.args.get('page', 1))
        size = int(request.args.get('size', 20))
    except (TypeError, ValueError):
        raise ApiError(400, '分页参数错误')
    page, size = max(page, 1), min(max(size, 1), 50)
    total = query.count()
    items = query.order_by(Review.created_at.desc(), Review.id.desc()) \
        .offset((page - 1) * size).limit(size).all()
    return ok({'total': total, 'list': [review_dict(item) for item in items]})

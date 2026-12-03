from datetime import datetime

from flask import Blueprint, g, request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from models import CATEGORIES, STATUS_TEXT, Favorite, Task, User, db
from services.payment import (
    add_transaction, fen_to_yuan, freeze_reward, money_text,
    refund_reward, release_reward, write_transaction, yuan_to_fen,
)
from utils.auth import login_required
from utils.errors import ApiError, ok

bp = Blueprint('tasks', __name__, url_prefix='/api/tasks')


def parse_deadline(value):
    if not value:
        raise ApiError(400, '截止时间不能为空')
    text = str(value).strip().replace('Z', '')
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        dt = None
        for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%d'):
            try:
                dt = datetime.strptime(text, fmt)
                break
            except ValueError:
                continue
        if dt is None:
            raise ApiError(400, '截止时间格式错误')
    if dt <= datetime.now():
        raise ApiError(400, '截止时间必须晚于当前时间')
    return dt


def expire_overdue_tasks():
    """懒处理过期任务：列表和详情查询前调用。"""
    with write_transaction():
        now = datetime.now()
        overdue = Task.query.filter(Task.status == 'pending', Task.deadline < now).all()
        for task in overdue:
            task.status = 'expired'
            task.updated_at = now
            refund_reward(task, '任务过期解冻退回 ' + money_text(task.reward))


def user_brief(user):
    if user is None:
        return None
    return {
        'id': user.id,
        'username': user.username,
        'nickname': user.nickname,
        'avatar': user.avatar or '',
    }


def task_dict(task, current_user_id=None, detail=False):
    publisher = db.session.get(User, task.publisher_id)
    accepter = db.session.get(User, task.accepter_id) if task.accepter_id else None
    result = {
        'id': task.id,
        'title': task.title,
        'category': task.category,
        'description': task.description,
        'reward': fen_to_yuan(task.reward),
        'location': task.location,
        'deadline': task.deadline.strftime('%Y-%m-%d %H:%M') if task.deadline else '',
        'status': task.status,
        'status_text': STATUS_TEXT.get(task.status, task.status),
        'publisher_id': task.publisher_id,
        'publisher': user_brief(publisher),
        'accepter_id': task.accepter_id,
        'accepter': user_brief(accepter),
        'views': task.views or 0,
        'created_at': task.created_at.strftime('%Y-%m-%d %H:%M') if task.created_at else '',
        'updated_at': task.updated_at.strftime('%Y-%m-%d %H:%M') if task.updated_at else '',
    }
    if detail:
        result['favorited'] = bool(
            current_user_id and Favorite.query.filter_by(
                user_id=current_user_id, task_id=task.id).first()
        )
    return result


def pagination_args():
    try:
        page = int(request.args.get('page', 1))
        size = int(request.args.get('size', 10))
    except (TypeError, ValueError):
        raise ApiError(400, '分页参数错误')
    return max(page, 1), min(max(size, 1), 50)


def _optional_user_id():
    try:
        verify_jwt_in_request(optional=True)
        identity = get_jwt_identity()
        return int(identity) if identity else None
    except Exception:
        return None


@bp.route('', methods=['GET'])
def list_tasks():
    expire_overdue_tasks()
    query = Task.query
    category = request.args.get('category', '').strip()
    status = request.args.get('status', '').strip()
    keyword = request.args.get('keyword', '').strip()
    sort = request.args.get('sort', 'latest').strip()
    if category:
        query = query.filter(Task.category == category)
    if status:
        query = query.filter(Task.status == status)
    if keyword:
        like = '%' + keyword + '%'
        query = query.filter(db.or_(Task.title.like(like), Task.description.like(like)))
    if sort == 'reward_desc':
        query = query.order_by(Task.reward.desc(), Task.views.desc(), Task.created_at.desc())
    elif sort == 'deadline_asc':
        query = query.order_by(Task.deadline.asc())
    else:
        query = query.order_by(Task.created_at.desc(), Task.id.desc())
    page, size = pagination_args()
    total = query.count()
    items = query.offset((page - 1) * size).limit(size).all()
    return ok({'total': total, 'list': [task_dict(item) for item in items]})


@bp.route('', methods=['POST'])
@login_required
def create_task():
    data = request.get_json(silent=True) or {}
    title = str(data.get('title') or '').strip()
    category = str(data.get('category') or '').strip()
    description = str(data.get('description') or '').strip()
    location = str(data.get('location') or '').strip()
    reward = yuan_to_fen(data.get('reward'))
    deadline = parse_deadline(data.get('deadline'))
    if not title or len(title) > 200:
        raise ApiError(400, '标题不能为空且不能超过 200 字')
    if category not in CATEGORIES:
        raise ApiError(400, '任务分类不合法')
    if not description:
        raise ApiError(400, '详细描述不能为空')
    if not location or len(location) > 100:
        raise ApiError(400, '地点不能为空且不能超过 100 字')

    user = g.current_user
    with write_transaction():
        task = Task(
            publisher_id=user.id, accepter_id=None, title=title,
            category=category, description=description, reward=reward,
            location=location, deadline=deadline, status='pending', views=0,
        )
        db.session.add(task)
        db.session.flush()
        freeze_reward(user, task)
    return ok(task_dict(task, user.id, detail=True), '发布成功')


@bp.get('/my/published')
@login_required
def my_published():
    expire_overdue_tasks()
    query = Task.query.filter(Task.publisher_id == g.current_user.id)
    status = request.args.get('status', '').strip()
    if status:
        query = query.filter(Task.status == status)
    page, size = pagination_args()
    total = query.count()
    items = query.order_by(Task.created_at.desc()).offset((page - 1) * size).limit(size).all()
    return ok({'total': total, 'list': [task_dict(item) for item in items]})


@bp.get('/my/accepted')
@login_required
def my_accepted():
    expire_overdue_tasks()
    query = Task.query.filter(Task.accepter_id == g.current_user.id)
    status = request.args.get('status', '').strip()
    if status:
        query = query.filter(Task.status == status)
    page, size = pagination_args()
    total = query.count()
    items = query.order_by(Task.created_at.desc()).offset((page - 1) * size).limit(size).all()
    return ok({'total': total, 'list': [task_dict(item) for item in items]})


@bp.get('/<int:task_id>')
def task_detail(task_id):
    expire_overdue_tasks()
    current_user_id = _optional_user_id()
    with write_transaction():
        task = db.session.get(Task, task_id)
        if task is None:
            raise ApiError(404, '任务不存在')
        task.views = (task.views or 0) + 1
    return ok(task_dict(task, current_user_id, detail=True))


@bp.put('/<int:task_id>')
@login_required
def edit_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        raise ApiError(404, '任务不存在')
    if task.publisher_id != g.current_user.id:
        raise ApiError(403, '无权修改别人的任务')
    if task.status != 'pending':
        raise ApiError(409, '状态不正确，只有待接单的任务可以编辑')
    data = request.get_json(silent=True) or {}
    user = g.current_user

    with write_transaction():
        if 'reward' in data:
            new_reward = yuan_to_fen(data.get('reward'))
            diff = new_reward - task.reward
            if diff > 0:
                if user.balance < diff:
                    raise ApiError(409, '余额不足，请充值')
                user.balance -= diff
                user.frozen += diff
                add_transaction(user.id, 'freeze', 0,
                                '修改悬赏金补冻结 ' + money_text(diff), task.id)
            elif diff < 0:
                back = -diff
                if user.frozen < back:
                    raise ApiError(500, '冻结金额异常')
                user.frozen -= back
                user.balance += back
                add_transaction(user.id, 'unfreeze', 0,
                                '修改悬赏金解冻 ' + money_text(back), task.id)
            task.reward = new_reward
        if 'title' in data:
            title = str(data.get('title') or '').strip()
            if not title or len(title) > 200:
                raise ApiError(400, '标题不能为空且不能超过 200 字')
            task.title = title
        if 'category' in data:
            category = str(data.get('category') or '').strip()
            if category not in CATEGORIES:
                raise ApiError(400, '任务分类不合法')
            task.category = category
        if 'description' in data:
            description = str(data.get('description') or '').strip()
            if not description:
                raise ApiError(400, '详细描述不能为空')
            task.description = description
        if 'location' in data:
            location = str(data.get('location') or '').strip()
            if not location or len(location) > 100:
                raise ApiError(400, '地点不能为空且不能超过 100 字')
            task.location = location
        if 'deadline' in data:
            task.deadline = parse_deadline(data.get('deadline'))
        task.updated_at = datetime.now()
    return ok(task_dict(task, user.id, detail=True), '修改成功')


@bp.post('/<int:task_id>/cancel')
@login_required
def cancel_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        raise ApiError(404, '任务不存在')
    if task.publisher_id != g.current_user.id:
        raise ApiError(403, '无权取消别人的任务')
    if task.status != 'pending':
        raise ApiError(409, '状态不正确，只有待接单的任务可以取消')
    with write_transaction():
        task.status = 'cancelled'
        task.updated_at = datetime.now()
        refund_reward(task, '取消任务解冻退回 ' + money_text(task.reward))
    return ok(task_dict(task, g.current_user.id, detail=True), '已取消')


@bp.post('/<int:task_id>/accept')
@login_required
def accept_task(task_id):
    user = g.current_user
    with write_transaction():
        task = db.session.get(Task, task_id)
        if task is None:
            raise ApiError(404, '任务不存在')
        if task.publisher_id == user.id:
            raise ApiError(403, '不能接自己的任务')
        if task.status != 'pending':
            message = '任务已被接单' if task.status in ('accepted', 'confirming', 'completed') else '状态不正确'
            raise ApiError(409, message)
        if task.deadline < datetime.now():
            raise ApiError(409, '任务已过期')
        task.accepter_id = user.id
        task.status = 'accepted'
        task.updated_at = datetime.now()
    return ok(task_dict(task, user.id, detail=True), '接单成功')


@bp.post('/<int:task_id>/complete')
@login_required
def complete_task(task_id):
    with write_transaction():
        task = db.session.get(Task, task_id)
        if task is None:
            raise ApiError(404, '任务不存在')
        if task.accepter_id != g.current_user.id:
            raise ApiError(403, '只有接单者可以提交完成')
        if task.status != 'accepted':
            raise ApiError(409, '状态不正确')
        task.status = 'confirming'
        task.updated_at = datetime.now()
    return ok(task_dict(task, g.current_user.id, detail=True), '已提交完成')


@bp.post('/<int:task_id>/confirm')
@login_required
def confirm_task(task_id):
    with write_transaction():
        task = db.session.get(Task, task_id)
        if task is None:
            raise ApiError(404, '任务不存在')
        if task.publisher_id != g.current_user.id:
            raise ApiError(403, '只有发布者可以确认完成')
        if task.status != 'confirming':
            raise ApiError(409, '状态不正确')
        task.status = 'completed'
        task.updated_at = datetime.now()
        release_reward(task)
        publisher = db.session.get(User, task.publisher_id)
        accepter = db.session.get(User, task.accepter_id)
        publisher.credit = min(100, (publisher.credit or 0) + 1)
        accepter.credit = min(100, (accepter.credit or 0) + 1)
    return ok(task_dict(task, g.current_user.id, detail=True), '确认完成，悬赏金已划转')


@bp.post('/<int:task_id>/cancel-accept')
@login_required
def cancel_accept(task_id):
    with write_transaction():
        task = db.session.get(Task, task_id)
        if task is None:
            raise ApiError(404, '任务不存在')
        if task.accepter_id != g.current_user.id:
            raise ApiError(403, '只有接单者可以取消接单')
        if task.status != 'accepted':
            raise ApiError(409, '状态不正确')
        accepter = db.session.get(User, task.accepter_id)
        accepter.credit = max(0, (accepter.credit or 0) - 5)
        task.accepter_id = None
        task.status = 'pending'
        task.updated_at = datetime.now()
        refund_reward(task, '取消接单解冻退回 ' + money_text(task.reward))
    return ok(task_dict(task, g.current_user.id, detail=True), '已取消接单')

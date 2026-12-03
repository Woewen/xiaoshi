from flask import Blueprint, g, request

from models import Comment, Favorite, Review, Task, db
from routes.tasks import task_dict
from services.payment import money_text, refund_reward, write_transaction
from utils.auth import admin_required
from utils.errors import ApiError, ok

bp = Blueprint('admin', __name__, url_prefix='/api/admin')


def _page_args():
    try:
        page = int(request.args.get('page', 1))
        size = int(request.args.get('size', 10))
    except (TypeError, ValueError):
        raise ApiError(400, '分页参数错误')
    return max(page, 1), min(max(size, 1), 50)


@bp.get('/tasks')
@admin_required
def review_list():
    query = Task.query
    status = request.args.get('status', '').strip()
    if status:
        query = query.filter(Task.status == status)
    page, size = _page_args()
    total = query.count()
    items = query.order_by(Task.created_at.desc()).offset((page - 1) * size).limit(size).all()
    return ok({'total': total, 'list': [task_dict(item) for item in items]})


@bp.post('/tasks/<int:task_id>/review')
@admin_required
def review_task(task_id):
    action = str((request.get_json(silent=True) or {}).get('action') or '').strip()
    if action not in ('approve', 'reject'):
        raise ApiError(400, 'action 必须是 approve 或 reject')
    task = db.session.get(Task, task_id)
    if task is None:
        raise ApiError(404, '任务不存在')
    if action == 'approve':
        return ok(task_dict(task, g.current_user.id, detail=True), '审核通过')
    if task.status != 'pending':
        raise ApiError(409, '状态不正确，只能驳回待接单任务')
    with write_transaction():
        task.status = 'cancelled'
        refund_reward(task, '管理员驳回解冻退回 ' + money_text(task.reward))
    return ok(task_dict(task, g.current_user.id, detail=True), '已驳回任务')


@bp.delete('/tasks/<int:task_id>')
@admin_required
def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        raise ApiError(404, '任务不存在')
    with write_transaction():
        # 冻结中的钱先退回发布者，资金流水保留用于对账
        if task.status in ('pending', 'accepted', 'confirming'):
            refund_reward(task, '管理员删除任务解冻退回 ' + money_text(task.reward))
        for model in (Review, Favorite, Comment):
            for item in model.query.filter_by(task_id=task_id).all():
                db.session.delete(item)
        db.session.delete(task)
    return ok({'message': '已删除'}, '已删除')


@bp.get('/reports')
@admin_required
def reports():
    """举报与申诉属内测版功能，当前版本返回空列表。"""
    page, size = _page_args()
    return ok({'total': 0, 'list': []})

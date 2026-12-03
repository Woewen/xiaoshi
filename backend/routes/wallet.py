from flask import Blueprint, g, request

from models import WalletTransaction, db
from services.payment import add_transaction, fen_to_yuan, money_text, write_transaction, yuan_to_fen
from utils.auth import login_required
from utils.errors import ApiError, ok

bp = Blueprint('wallet', __name__, url_prefix='/api/wallet')

TYPE_TEXT = {
    'freeze': '冻结',
    'unfreeze': '解冻',
    'income': '收入',
    'expense': '支出',
    'recharge': '充值',
}


def wallet_data(user):
    return {'balance': fen_to_yuan(user.balance), 'frozen': fen_to_yuan(user.frozen)}


@bp.route('', methods=['GET'])
@login_required
def my_wallet():
    return ok(wallet_data(g.current_user))


@bp.get('/<int:user_id>')
@login_required
def user_wallet(user_id):
    """用户确认：按用户查钱包，查别人必须后端返回 403。"""
    if user_id != g.current_user.id:
        raise ApiError(403, '无权查看别人的钱包')
    return ok(wallet_data(g.current_user))


@bp.post('/recharge')
@login_required
def recharge():
    data = request.get_json(silent=True) or {}
    amount = yuan_to_fen(data.get('amount'))
    with write_transaction():
        g.current_user.balance += amount
        add_transaction(g.current_user.id, 'recharge', amount,
                        '模拟充值 ' + money_text(amount) + '（演示，无真实扣款）')
    return ok({'balance': fen_to_yuan(g.current_user.balance)}, '充值成功（演示）')


@bp.post('/withdraw')
@login_required
def withdraw():
    data = request.get_json(silent=True) or {}
    amount = yuan_to_fen(data.get('amount'))
    if amount > g.current_user.balance:
        raise ApiError(409, '余额不足')
    with write_transaction():
        g.current_user.balance -= amount
        add_transaction(g.current_user.id, 'expense', -amount,
                        '提现 ' + money_text(amount) + '（演示，不产生真实转账）')
    return ok({'balance': fen_to_yuan(g.current_user.balance)}, '提现成功（演示）')


@bp.get('/transactions')
@login_required
def transactions():
    query = WalletTransaction.query.filter(WalletTransaction.user_id == g.current_user.id)
    tx_type = request.args.get('type', '').strip()
    if tx_type:
        query = query.filter(WalletTransaction.type == tx_type)
    try:
        page = int(request.args.get('page', 1))
        size = int(request.args.get('size', 20))
    except (TypeError, ValueError):
        raise ApiError(400, '分页参数错误')
    page, size = max(page, 1), min(max(size, 1), 50)
    total = query.count()
    items = query.order_by(WalletTransaction.created_at.desc(), WalletTransaction.id.desc()) \
        .offset((page - 1) * size).limit(size).all()
    return ok({
        'total': total,
        'list': [{
            'id': item.id,
            'type': item.type,
            'type_text': TYPE_TEXT.get(item.type, item.type),
            'amount': fen_to_yuan(item.amount),
            'remark': item.remark or '',
            'task_id': item.task_id,
            'created_at': item.created_at.strftime('%Y-%m-%d %H:%M:%S') if item.created_at else '',
        } for item in items],
    })

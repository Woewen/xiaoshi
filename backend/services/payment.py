"""虚拟钱包支付服务。

金额在数据库中一律用整数「分」表示，接口层用「元」。
冻结 / 划转 / 解冻全部通过 write_transaction 包住，保证要么全成功要么全回滚。
"""
from contextlib import contextmanager
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import threading

from models import User, WalletTransaction, db
from utils.errors import ApiError

# 开发期 Flask 单进程；用进程锁保证并发接单 / 资金操作串行化。
WRITE_LOCK = threading.RLock()


@contextmanager
def write_transaction():
    with WRITE_LOCK:
        try:
            yield
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise


def yuan_to_fen(value):
    if value is None or value == '':
        raise ApiError(400, '金额不能为空')
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ApiError(400, '金额格式错误')
    if not amount.is_finite() or amount <= 0:
        raise ApiError(400, '金额必须大于 0')
    fen = int((amount * 100).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
    if fen <= 0:
        raise ApiError(400, '金额必须大于 0')
    return fen


def fen_to_yuan(fen):
    return float((Decimal(int(fen or 0)) / 100).quantize(Decimal('0.01')))


def money_text(fen):
    return '%g 元' % fen_to_yuan(fen)


def add_transaction(user_id, tx_type, amount_fen, remark, task_id=None):
    db.session.add(WalletTransaction(
        user_id=user_id,
        type=tx_type,
        amount=amount_fen,
        remark=remark,
        task_id=task_id,
    ))


def freeze_reward(user, task):
    """发布任务：余额 -> 冻结，记一条 freeze 流水（总额不变，amount=0）。"""
    if user.balance < task.reward:
        raise ApiError(409, '余额不足，请充值')
    user.balance -= task.reward
    user.frozen += task.reward
    add_transaction(user.id, 'freeze', 0,
                    '发布任务冻结 ' + money_text(task.reward), task.id)


def release_reward(task):
    """确认完成：发布者冻结 -> 接单者余额，记两条流水。"""
    publisher = db.session.get(User, task.publisher_id)
    accepter = db.session.get(User, task.accepter_id)
    if publisher is None or accepter is None:
        raise ApiError(404, '用户不存在，无法结算')
    if publisher.frozen < task.reward:
        raise ApiError(500, '冻结金额异常，无法结算')
    publisher.frozen -= task.reward
    accepter.balance += task.reward
    add_transaction(publisher.id, 'expense', -task.reward,
                    '任务完成划转 ' + money_text(task.reward), task.id)
    add_transaction(accepter.id, 'income', task.reward,
                    '完成任务收入 ' + money_text(task.reward), task.id)


def refund_reward(task, remark=None):
    """取消 / 过期 / 修改悬赏金调低：冻结 -> 发布者余额，记一条 unfreeze。"""
    publisher = db.session.get(User, task.publisher_id)
    if publisher is None:
        raise ApiError(404, '用户不存在，无法解冻')
    if publisher.frozen < task.reward:
        raise ApiError(500, '冻结金额异常，无法解冻')
    publisher.frozen -= task.reward
    publisher.balance += task.reward
    add_transaction(publisher.id, 'unfreeze', 0,
                    remark or ('任务解冻退回 ' + money_text(task.reward)), task.id)

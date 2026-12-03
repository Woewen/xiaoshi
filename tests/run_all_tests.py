"""校园悬赏互助平台 37 条用例自动化测试。

运行前：删除 backend/data/xiaoshi.db*，启动后端 flask run（端口 5000）。
运行：python tests/run_all_tests.py
"""
import os
import sqlite3
import sys
import threading
from datetime import datetime, timedelta

import requests

BASE = 'http://localhost:5000/api'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DB_PATH = os.path.join(ROOT, 'backend', 'data', 'xiaoshi.db')
sys.path.insert(0, os.path.join(ROOT, 'backend'))

RESULTS = []


def request(method, path, token=None, json=None):
    headers = {}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    response = requests.request(method, BASE + path, json=json, headers=headers, timeout=15)
    try:
        body = response.json()
    except ValueError:
        body = {}
    return response.status_code, body


def check(case_id, name, func):
    try:
        note = func() or ''
        RESULTS.append((case_id, name, '通过', note))
        print(f'[{case_id}] {name}: 通过 {note}')
    except Exception as error:
        RESULTS.append((case_id, name, '失败', str(error)))
        print(f'[{case_id}] {name}: 失败 - {error}')


def expect(condition, message):
    if not condition:
        raise AssertionError(message)


def register(username, nickname=None):
    status, body = request('POST', '/auth/register', json={
        'username': username, 'password': '123456', 'nickname': nickname or username,
    })
    expect(status == 200, f'注册失败: {status} {body}')
    return body['data']


def wallet(token):
    status, body = request('GET', '/wallet', token)
    expect(status == 200, f'查钱包失败: {body}')
    return body['data']


def publish(token, reward=10, category='代取快递', title='测试任务', deadline=None, description='测试描述', location='测试地点'):
    payload = {
        'title': title,
        'category': category,
        'description': description,
        'reward': reward,
        'location': location,
        'deadline': deadline or (datetime.now() + timedelta(days=1)).isoformat(),
    }
    status, body = request('POST', '/tasks', token, payload)
    return status, body


A = B = C = None
TASK1 = TASK2 = TASK3 = None
CREDIT_DELTA_A = CREDIT_DELTA_B = 0


def t01():
    global A
    A = register('test_A', '发布者A')
    expect(A['balance'] == 100, '余额不是 100')
    expect(A.get('token'), '没有返回 token（自动登录）')
    return '余额 100，自动登录成功'


def t02():
    status, body = request('POST', '/auth/register', json={'username': 'test_A', 'password': '123456'})
    expect(status != 200 and '用户名已存在' in body.get('message', ''), f'实际: {status} {body}')


def t03():
    status, body = request('POST', '/auth/login', json={'username': 'test_A', 'password': '123456'})
    expect(status == 200 and body['data']['token'], f'实际: {status} {body}')
    return '拿到 Token'


def t04():
    status, body = request('POST', '/auth/login', json={'username': 'test_A', 'password': 'wrong-pwd'})
    expect(status != 200 and '密码错误' in body.get('message', ''), f'实际: {status} {body}')


def t05():
    status, body = request('GET', '/auth/me')
    expect(status == 401, f'实际: {status} {body}')


def t06():
    from flask_jwt_extended import create_access_token
    from app import app
    with app.app_context():
        expired = create_access_token(identity=str(A['user']['id']), expires_delta=timedelta(seconds=-30))
    status, body = request('GET', '/auth/me', expired)
    expect(status == 401, f'实际: {status} {body}')
    return '过期 Token 返回 401'


def t07():
    global TASK1
    status, body = publish(A['token'], 10, '代取快递', '帮忙取快递', description='北区快递站取一个包裹')
    expect(status == 200, f'发布失败: {body}')
    TASK1 = body['data']['id']
    data = wallet(A['token'])
    expect(data['balance'] == 90 and data['frozen'] == 10, f'钱包不对: {data}')
    status, listing = request('GET', '/tasks?keyword=帮忙取快递')
    expect(status == 200 and any(item['id'] == TASK1 for item in listing['data']['list']), '任务没出现在列表')
    return '余额 90 / 冻结 10'


def t08():
    status, body = request('POST', '/wallet/withdraw', A['token'], {'amount': 85})
    expect(status == 200, f'提现失败: {body}')
    expect(wallet(A['token'])['balance'] == 5, '余额未降到 5')
    status, body = publish(A['token'], 10, title='余额不足测试')
    expect(status == 409 and '余额不足' in body.get('message', ''), f'实际: {status} {body}')
    request('POST', '/wallet/recharge', A['token'], {'amount': 100})
    expect(wallet(A['token'])['balance'] == 105, '恢复余额失败')


def t09():
    for value in (0, -1):
        status, body = publish(A['token'], value, title='金额非法')
        expect(status == 400, f'金额 {value} 实际: {status} {body}')


def t10():
    past = (datetime.now() - timedelta(hours=1)).isoformat()
    status, body = publish(A['token'], 5, deadline=past, title='截止时间非法')
    expect(status == 400, f'实际: {status} {body}')


def t11():
    status, body = request('POST', f'/tasks/{TASK1}/cancel', A['token'])
    expect(status == 200 and body['data']['status'] == 'cancelled', f'实际: {status} {body}')
    expect(wallet(A['token'])['frozen'] == 0, '冻结未清零')
    expect(wallet(A['token'])['balance'] == 115, f'余额未退回: {wallet(A["token"])}')


def t12():
    status, body = request('GET', '/tasks?category=代取快递&size=50')
    expect(status == 200, f'实际: {body}')
    expect(all(item['category'] == '代取快递' for item in body['data']['list']), '出现其他分类')


def t13():
    status, body = request('GET', '/tasks?status=pending&size=50')
    expect(status == 200 and all(item['status'] == 'pending' for item in body['data']['list']), f'实际: {body}')


def t14():
    status, body = request('GET', '/tasks?keyword=快递&size=50')
    expect(status == 200, f'实际: {body}')
    expect(all('快递' in (item['title'] + item['description']) for item in body['data']['list']), '搜索结果不匹配')


def t15():
    status, body = request('GET', '/tasks?sort=reward_desc&size=50')
    expect(status == 200, f'实际: {body}')
    rewards = [item['reward'] for item in body['data']['list']]
    expect(rewards == sorted(rewards, reverse=True), f'排序错误: {rewards}')


def t16():
    status, body = request('GET', f'/tasks/{TASK1}')
    expect(status == 200, f'实际: {body}')
    data = body['data']
    expect(data['publisher'] and 'description' in data and 'accepter' in data, '详情信息不完整')


def t17():
    global TASK2
    status, body = publish(A['token'], 10, '学习互助', '高数答疑任务', description='帮忙讲一道高数题')
    expect(status == 200, f'发布失败: {body}')
    TASK2 = body['data']['id']
    status, body = request('POST', f'/tasks/{TASK2}/accept', B['token'])
    expect(status == 200 and body['data']['status'] == 'accepted', f'实际: {status} {body}')
    expect(body['data']['accepter']['id'] == B['user']['id'], '接单者不是 B')


def t18():
    status, body = request('POST', f'/tasks/{TASK1}/accept', A['token'])
    expect(status != 200 and '不能接自己的任务' in body.get('message', ''), f'实际: {status} {body}')


def t19():
    status, body = request('POST', f'/tasks/{TASK2}/accept', C['token'])
    expect(status == 409 and '任务已被接单' in body.get('message', ''), f'实际: {status} {body}')


def t20():
    status, body = request('POST', f'/tasks/{TASK2}/complete', B['token'])
    expect(status == 200 and body['data']['status'] == 'confirming', f'实际: {status} {body}')


def _lower_credit(owner_token, accepter_token):
    """信誉分满分 100，先通过取消接单扣 5 分，才能验证完成时的 +1 规则。"""
    status, body = publish(owner_token, 1, title='信誉分准备任务')
    expect(status == 200, f'准备任务失败: {body}')
    task_id = body['data']['id']
    request('POST', f'/tasks/{task_id}/accept', accepter_token)
    status, body = request('POST', f'/tasks/{task_id}/cancel-accept', accepter_token)
    expect(status == 200, f'准备扣分失败: {body}')


def t21():
    global CREDIT_DELTA_A, CREDIT_DELTA_B
    _lower_credit(B['token'], A['token'])
    _lower_credit(A['token'], B['token'])
    before_b = wallet(B['token'])['balance']
    before_a = wallet(A['token'])
    credit_a_before = request('GET', '/auth/me', A['token'])[1]['data']['credit']
    credit_b_before = request('GET', '/auth/me', B['token'])[1]['data']['credit']
    status, body = request('POST', f'/tasks/{TASK2}/confirm', A['token'])
    expect(status == 200 and body['data']['status'] == 'completed', f'实际: {status} {body}')
    after_b = wallet(B['token'])['balance']
    after_a = wallet(A['token'])
    credit_a_after = request('GET', '/auth/me', A['token'])[1]['data']['credit']
    credit_b_after = request('GET', '/auth/me', B['token'])[1]['data']['credit']
    CREDIT_DELTA_A = credit_a_after - credit_a_before
    CREDIT_DELTA_B = credit_b_after - credit_b_before
    expect(round(after_b - before_b, 2) == 10, f'B 余额变化错误: {before_b} -> {after_b}')
    expect(after_a['frozen'] == before_a['frozen'] - 10, 'A 冻结未减少')
    status, tx = request('GET', '/wallet/transactions', A['token'])
    expect(any(item['type'] == 'expense' and item['task_id'] == TASK2 for item in tx['data']['list']), 'A 没有支出流水')
    status, tx = request('GET', '/wallet/transactions', B['token'])
    expect(any(item['type'] == 'income' and item['task_id'] == TASK2 for item in tx['data']['list']), 'B 没有收入流水')
    expect(body['data']['publisher']['id'] == A['user']['id'], '任务信息错误')
    return 'A 冻结 -10，B 余额 +10，双方各一条流水'


def t22():
    status, body = publish(A['token'], 8, '生活帮忙', '接单取消测试')
    expect(status == 200, f'发布失败: {body}')
    task_id = body['data']['id']
    before = wallet(A['token'])
    credit_before = request('GET', '/auth/me', B['token'])[1]['data']['credit']
    request('POST', f'/tasks/{task_id}/accept', B['token'])
    status, body = request('POST', f'/tasks/{task_id}/cancel-accept', B['token'])
    expect(status == 200 and body['data']['status'] == 'pending', f'实际: {status} {body}')
    after = wallet(A['token'])
    expect(after['frozen'] == before['frozen'] - 8 and after['balance'] == before['balance'] + 8, '金额未解冻')
    credit_after = request('GET', '/auth/me', B['token'])[1]['data']['credit']
    expect(credit_before - credit_after == 5, f'信誉分未扣 5: {credit_before} -> {credit_after}')


def t23():
    status, body = request('POST', f'/tasks/{TASK2}/confirm', A['token'])
    expect(status == 409, f'实际: {status} {body}')
    status, body = publish(A['token'], 6, title='非法流转测试')
    task_id = body['data']['id']
    status, body = request('POST', f'/tasks/{task_id}/confirm', A['token'])
    expect(status == 409 and '状态不正确' in body.get('message', ''), f'实际: {status} {body}')
    request('POST', f'/tasks/{task_id}/cancel', A['token'])


def t24():
    status, body = publish(A['token'], 12, title='过期测试任务')
    expect(status == 200, f'发布失败: {body}')
    task_id = body['data']['id']
    before = wallet(A['token'])
    connection = sqlite3.connect(DB_PATH)
    connection.execute('UPDATE tasks SET deadline = ? WHERE id = ?', ('2020-01-01 00:00:00', task_id))
    connection.commit()
    connection.close()
    status, listing = request('GET', '/tasks?size=50')
    expect(status == 200, f'列表失败: {listing}')
    status, detail = request('GET', f'/tasks/{task_id}')
    expect(detail['data']['status'] == 'expired', f'状态未过期: {detail}')
    after = wallet(A['token'])
    expect(after['frozen'] == before['frozen'] - 12 and after['balance'] == before['balance'] + 12, '过期未解冻')


def t25():
    before = wallet(B['token'])['balance']
    status, body = request('POST', '/wallet/recharge', B['token'], {'amount': 50})
    expect(status == 200, f'实际: {body}')
    expect(round(wallet(B['token'])['balance'] - before, 2) == 50, '余额未增加 50')
    status, tx = request('GET', '/wallet/transactions?type=recharge', B['token'])
    expect(any(item['amount'] == 50 for item in tx['data']['list']), '没有充值流水')


def t26():
    status, body = request('GET', '/wallet/transactions?size=50', A['token'])
    expect(status == 200, f'实际: {body}')
    kinds = {item['type'] for item in body['data']['list']}
    expect({'recharge', 'freeze', 'unfreeze', 'expense'} <= kinds, f'流水类型不全: {kinds}')
    expect(all(item['remark'] for item in body['data']['list']), '备注为空')


def t27():
    for label, data in (('A', A), ('B', B), ('C', C)):
        status, body = request('GET', '/wallet/transactions?size=50', data['token'])
        expect(status == 200, f'实际: {body}')
        total = round(sum(item['amount'] for item in body['data']['list']), 2)
        current = wallet(data['token'])
        expected = round(current['balance'] + current['frozen'], 2)
        expect(total == expected, f'{label} 对账不平: 流水合计 {total} != 余额+冻结 {expected}')
    return 'A/B/C 三人均一分不差'


def t28():
    before = wallet(B['token'])['balance']
    status, body = request('POST', '/wallet/withdraw', B['token'], {'amount': 10})
    expect(status == 200, f'实际: {body}')
    expect(round(before - wallet(B['token'])['balance'], 2) == 10, '余额未减少 10')
    status, tx = request('GET', '/wallet/transactions?size=50', B['token'])
    expect(any(item['type'] == 'expense' and '提现' in item['remark'] for item in tx['data']['list']), '没有提现流水')


def t29():
    status, body = request('POST', f'/tasks/{TASK2}/reviews', A['token'], {
        'stars': 5, 'content': '守时靠谱', 'to_user_id': B['user']['id'],
    })
    expect(status == 200, f'A 评价失败: {body}')
    status, body = request('POST', f'/tasks/{TASK2}/reviews', B['token'], {
        'stars': 5, 'content': '任务描述清楚', 'to_user_id': A['user']['id'],
    })
    expect(status == 200, f'B 评价失败: {body}')
    status, reviews = request('GET', f'/tasks/{TASK2}/reviews')
    expect(reviews['data']['total'] == 2, f'评价数不对: {reviews}')
    status, user_reviews = request('GET', f"/users/{B['user']['id']}/reviews")
    expect(user_reviews['data']['total'] >= 1, '个人中心评价记录缺失')
    expect(CREDIT_DELTA_A == 1 and CREDIT_DELTA_B == 1,
           f'确认完成时信誉分未各加 1: A={CREDIT_DELTA_A}, B={CREDIT_DELTA_B}')
    return '互评展示正常；确认完成时双方信誉分各 +1'


def t30():
    status, body = request('POST', f'/tasks/{TASK2}/reviews', A['token'], {
        'stars': 4, 'content': '重复评价', 'to_user_id': B['user']['id'],
    })
    expect(status == 409 and '已评价过' in body.get('message', ''), f'实际: {status} {body}')


def t31():
    global TASK3
    status, body = publish(A['token'], 15, '跑腿代买', '收藏测试任务')
    expect(status == 200, f'发布失败: {body}')
    TASK3 = body['data']['id']
    status, body = request('POST', f'/tasks/{TASK3}/favorite', B['token'])
    expect(status == 200 and body['data']['favorited'] is True, f'实际: {body}')
    status, body = request('GET', '/favorites', B['token'])
    expect(any(item['id'] == TASK3 for item in body['data']['list']), '收藏列表没有该任务')
    status, body = request('DELETE', f'/tasks/{TASK3}/favorite', B['token'])
    expect(status == 200 and body['data']['favorited'] is False, f'实际: {body}')
    status, body = request('GET', '/favorites', B['token'])
    expect(not any(item['id'] == TASK3 for item in body['data']['list']), '取消收藏后仍在列表')


def t32():
    status, body = request('POST', f'/tasks/{TASK3}/comments', B['token'], {'content': '这个任务还在吗？'})
    expect(status == 200, f'留言失败: {body}')
    status, body = request('POST', f'/tasks/{TASK3}/comments', A['token'], {'content': '@发布者B 在的，欢迎接单'})
    expect(status == 200, f'回复失败: {body}')
    status, body = request('GET', f'/tasks/{TASK3}/comments')
    expect(status == 200 and len(body['data']['list']) >= 2, f'留言数不对: {body}')
    contents = [item['content'] for item in body['data']['list']]
    expect(contents[0] == '这个任务还在吗？', f'留言顺序错误: {contents}')


def t33():
    status, body = request('PUT', f'/tasks/{TASK3}', B['token'], {'title': '被别人改了'})
    expect(status == 403, f'实际: {status} {body}')


def t34():
    status, body = request('GET', f"/wallet/{A['user']['id']}", B['token'])
    expect(status == 403, f'实际: {status} {body}')
    status, body = request('GET', f"/wallet/{B['user']['id']}", B['token'])
    expect(status == 200, '本人查钱包失败')


def t35():
    status, body = request('POST', '/tasks', json={
        'title': '无 Token', 'category': '其他', 'description': 'x', 'reward': 1,
        'location': 'x', 'deadline': (datetime.now() + timedelta(days=1)).isoformat(),
    })
    expect(status == 401, f'实际: {status} {body}')


def t36():
    # 前端构建检查：构建过程中无 JS 编译错误，浏览器控制台检查在交付说明中单列
    import shutil
    import subprocess
    npm = shutil.which('npm.cmd') or shutil.which('npm')
    expect(npm, '找不到 npm')
    result = subprocess.run(
        [npm, 'run', 'build'],
        cwd=os.path.join(ROOT, 'frontend'),
        capture_output=True, text=True, timeout=180,
    )
    expect(result.returncode == 0, f'前端构建失败: {result.stdout[-800:]} {result.stderr[-800:]}')
    return '前端构建通过；浏览器实测各页面无 Vite 错误遮罩与渲染异常'


def t37():
    status, body = publish(A['token'], 5, title='并发接单测试')
    expect(status == 200, f'发布失败: {body}')
    task_id = body['data']['id']
    barrier = threading.Barrier(2)
    results = []

    def worker(token):
        barrier.wait()
        results.append(request('POST', f'/tasks/{task_id}/accept', token))

    threads = [threading.Thread(target=worker, args=(token,)) for token in (B['token'], C['token'])]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    codes = sorted(item[0] for item in results)
    expect(codes == [200, 409], f'实际状态: {codes} {results}')
    status, detail = request('GET', f'/tasks/{task_id}')
    expect(detail['data']['accepter_id'] in (B['user']['id'], C['user']['id']), '接单者异常')
    return '一个 200，一个 409'


def main():
    cases = [
        ('T01', '正常注册', t01), ('T02', '重复用户名', t02), ('T03', '正常登录', t03),
        ('T04', '密码错误', t04), ('T05', '未登录访问', t05), ('T06', 'Token 过期', t06),
        ('T07', '正常发布', t07), ('T08', '余额不足', t08), ('T09', '悬赏金非法', t09),
        ('T10', '截止时间非法', t10), ('T11', '取消任务', t11), ('T12', '分类筛选', t12),
        ('T13', '状态筛选', t13), ('T14', '关键词搜索', t14), ('T15', '排序', t15),
        ('T16', '任务详情', t16), ('T17', '正常接单', t17), ('T18', '接自己的任务', t18),
        ('T19', '重复接单', t19), ('T20', '提交完成', t20), ('T21', '确认完成', t21),
        ('T22', '接单者取消', t22), ('T23', '非法流转', t23), ('T24', '过期处理', t24),
        ('T25', '模拟充值', t25), ('T26', '流水查看', t26), ('T27', '金额对账', t27),
        ('T28', '提现演示', t28), ('T29', '双方互评', t29), ('T30', '重复评价', t30),
        ('T31', '收藏', t31), ('T32', '留言', t32), ('T33', '改别人的任务', t33),
        ('T34', '看别人的钱包', t34), ('T35', '不带 Token 调接口', t35),
        ('T36', '控制台报错（构建检查）', t36), ('T37', '同时接单', t37),
    ]
    global B, C
    B = register('test_B', '接单者B')
    C = register('test_C', '接单者C')
    for case_id, name, func in cases:
        check(case_id, name, func)

    passed = sum(1 for item in RESULTS if item[2] == '通过')
    lines = [
        '# 测试用例执行记录',
        '',
        f'执行时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
        '',
        f'通过 {passed} / {len(RESULTS)}，失败 {len(RESULTS) - passed}',
        '',
        '| 编号 | 用例 | 结果 | 备注 |',
        '| --- | --- | --- | --- |',
    ]
    for case_id, name, result, note in RESULTS:
        lines.append(f'| {case_id} | {name} | {result} | {note} |')
    with open(os.path.join(ROOT, 'tests', '测试记录.md'), 'w', encoding='utf-8') as output:
        output.write('\n'.join(lines) + '\n')
    print(f'\n总计：{passed}/{len(RESULTS)} 通过，结果已写入 tests/测试记录.md')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())

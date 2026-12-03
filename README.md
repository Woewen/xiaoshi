# 校拾 — 校园悬赏互助平台

校园悬赏互助平台「校拾」，实训项目。同学发布悬赏任务（代取快递、跑腿代买、学习互助等），其他同学接单完成，悬赏金通过平台虚拟钱包托管结算。

- 前端：Vue 3 + Vite + 组合式 API + Pinia + Vue Router
- 后端：Python + Flask + JWT + SQLAlchemy
- 数据库：SQLite（零安装）
- 支付：模拟支付，平台虚拟钱包托管（注册送 100 模拟币，发布时冻结悬赏金，确认完成划转，取消/过期解冻退回）

## 目录结构

```
backend/    Flask 后端（app.py 入口，routes/ 蓝图，services/payment.py 资金托管）
frontend/   Vue 3 前端（src/views 13 个页面，src/stores 两个 Pinia store）
tests/      后端自动化测试（37 条用例，run_all_tests.py 一键运行）
docs/       设计文档：需求分析、概要设计、接口设计、详细设计、测试
```

## 运行方法

后端（5000 端口）：

```bash
cd backend
python -m pip install -r requirements.txt
python app.py
```

前端（5173 端口）：

```bash
cd frontend
npm install
npm run dev
```

浏览器打开 http://localhost:5173 即可使用。

## 测试

```bash
# 先停掉后端，清空数据库，再重启后端，然后：
python tests/run_all_tests.py
```

37 条用例全部通过。测试记录见 `tests/测试记录.md`。

## 测试账号

| 账号 | 密码 | 说明 |
| --- | --- | --- |
| test_A / test_B / test_C | 123456 | 普通用户 |
| admin | admin123 | 管理员（审核、删除） |

新注册账号送 100 模拟币。

## 设计文档

见 `docs/`：01-需求分析、02-概要设计、03-接口设计、04-详细设计、05-测试（37 条用例）。

import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'xiaoshi-dev-secret-key-for-local-demo-2026')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'xiaoshi-jwt-secret-key-for-local-demo-2026')
    # 测试 Token 过期时可用环境变量 TOKEN_EXPIRE_MINUTES=1 启动后端
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=int(os.environ.get('TOKEN_EXPIRE_MINUTES', '1440')))
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(DATA_DIR, 'xiaoshi.db').replace('\\', '/')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

import os

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from sqlalchemy import event

from config import Config, DATA_DIR
from models import User, WalletTransaction, db
from utils.errors import register_error_handlers


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.json.ensure_ascii = False

    os.makedirs(DATA_DIR, exist_ok=True)
    db.init_app(app)
    JWTManager(app)
    CORS(app, supports_credentials=True)

    with app.app_context():
        @event.listens_for(db.engine, 'connect')
        def _sqlite_pragmas(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute('PRAGMA journal_mode=WAL')
            cursor.execute('PRAGMA busy_timeout=5000')
            cursor.close()

    from routes.auth import bp as auth_bp
    from routes.tasks import bp as tasks_bp
    from routes.wallet import bp as wallet_bp
    from routes.reviews import bp as reviews_bp
    from routes.social import bp as social_bp
    from routes.admin import bp as admin_bp

    for bp in (auth_bp, tasks_bp, wallet_bp, reviews_bp, social_bp, admin_bp):
        app.register_blueprint(bp)

    register_error_handlers(app)

    with app.app_context():
        db.create_all()
        _seed_admin()

    return app


def _seed_admin():
    if User.query.filter_by(username='admin').first():
        return
    from werkzeug.security import generate_password_hash
    admin = User(
        username='admin',
        password_hash=generate_password_hash('admin123', method='pbkdf2:sha256'),
        nickname='校拾管理员',
        balance=10000,
        frozen=0,
        credit=100,
        is_admin=1,
    )
    db.session.add(admin)
    db.session.flush()
    db.session.add(WalletTransaction(
        user_id=admin.id, type='recharge', amount=10000,
        remark='管理员账号预置 100 元', task_id=None,
    ))
    db.session.commit()


app = create_app()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)

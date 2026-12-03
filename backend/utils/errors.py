from flask import jsonify
from werkzeug.exceptions import HTTPException


class ApiError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code
        self.message = message


def ok(data=None, message='ok'):
    return jsonify({'code': 200, 'message': message, 'data': data}), 200


def fail(code, message):
    return jsonify({'code': code, 'message': message, 'data': None}), code


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def _api_error(error):
        return fail(error.code, error.message)

    @app.errorhandler(404)
    def _not_found(error):
        return fail(404, '资源不存在')

    @app.errorhandler(405)
    def _method_not_allowed(error):
        return fail(405, '请求方法不支持')

    # JWT 相关异常统一 401
    from flask_jwt_extended.exceptions import JWTExtendedException, NoAuthorizationError
    from jwt.exceptions import PyJWTError

    def _unauthorized(error):
        return fail(401, '未登录或 Token 无效、过期')

    for exc in (NoAuthorizationError, JWTExtendedException, PyJWTError):
        app.register_error_handler(exc, _unauthorized)

    @app.errorhandler(Exception)
    def _unexpected(error):
        if isinstance(error, HTTPException):
            return fail(error.code or 500, error.description)
        app.logger.exception(error)
        return fail(500, '服务器错误')

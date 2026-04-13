# 路由包初始化文件
# 文件位置: backend/routes/__init__.py

from flask import Blueprint

# 創建藍圖
auth_bp = Blueprint('auth', __name__, url_prefix='/api/v1/auth')
users_bp = Blueprint('users', __name__, url_prefix='/api/v1/users')
cats_bp = Blueprint('cats', __name__, url_prefix='/api/v1/cats')
feeding_bp = Blueprint('feeding', __name__, url_prefix='/api/v1/feeding-records')
health_bp = Blueprint('health', __name__, url_prefix='/api/v1/health')
commentary_bp = Blueprint('commentary', __name__, url_prefix='/api/v1/daily-commentaries')
notifications_bp = Blueprint('notifications', __name__, url_prefix='/api/v1/notifications')

__all__ = [
    'auth_bp',
    'users_bp',
    'cats_bp',
    'feeding_bp',
    'health_bp',
    'commentary_bp',
    'notifications_bp'
]

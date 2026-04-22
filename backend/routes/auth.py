# 貓咪照顧管理系統 - 認證 API 路由
# 文件位置: backend/routes/auth.py

from flask import Blueprint, request
from utils.response import ResponseFormatter
from utils.decorators import token_required, validate_json
from services.auth_service import AuthService

auth_bp = Blueprint('auth', __name__, url_prefix='/api/v1/auth')


@auth_bp.route('/register', methods=['POST'])
@validate_json
def register():
    """
    用戶註冊
    
    請求體:
        {
            "username": "username",
            "email": "email@example.com",
            "password": "password",
            "phone": "optional"
        }
    
    返回:
        {
            "success": true,
            "message": "註冊成功",
            "data": { user_data }
        }
    """
    data = request.get_json()
    
    # 驗證必填字段
    if not all(k in data for k in ['username', 'email', 'password']):
        return ResponseFormatter.error('缺少必填字段', 400, 'MISSING_FIELDS')
    
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    phone = data.get('phone', '').strip() if data.get('phone') else None
    
    # 調用服務層
    success, message, user_data = AuthService.register(username, email, password, phone)
    
    if success:
        return ResponseFormatter.created(user_data, message)
    else:
        return ResponseFormatter.error(message, 400, 'REGISTER_FAILED')


@auth_bp.route('/login', methods=['POST'])
@validate_json
def login():
    """
    用戶登錄
    
    請求體:
        {
            "username": "username or email",
            "password": "password"
        }
    
    返回:
        {
            "success": true,
            "message": "登錄成功",
            "data": {
                "user": { user_data },
                "token": "jwt_token"
            }
        }
    """
    data = request.get_json()
    
    # 驗證必填字段
    if not all(k in data for k in ['username', 'password']):
        return ResponseFormatter.error('缺少必填字段', 400, 'MISSING_FIELDS')
    
    username = data.get('username', '').strip()
    password = data.get('password', '')
    
    # 調用服務層
    success, message, token, user_data = AuthService.login(username, password)
    
    if success:
        return ResponseFormatter.success({
            'user': user_data,
            'token': token
        }, message)
    else:
        return ResponseFormatter.error(message, 401, 'LOGIN_FAILED')


@auth_bp.route('/refresh-token', methods=['POST'])
@token_required
def refresh_token(current_user=None):
    """
    刷新 Token
    
    返回:
        {
            "success": true,
            "message": "令牌已刷新",
            "data": {
                "token": "new_jwt_token"
            }
        }
    """
    success, message, token = AuthService.refresh_token(current_user.id)
    
    if success:
        return ResponseFormatter.success({'token': token}, message)
    else:
        return ResponseFormatter.error(message, 401, 'REFRESH_FAILED')


@auth_bp.route('/profile', methods=['GET'])
@token_required
def get_profile(current_user=None):
    """
    獲取用戶資料
    
    返回:
        {
            "success": true,
            "data": { user_data }
        }
    """
    user_data = AuthService.get_user_profile(current_user.id)
    
    if user_data:
        return ResponseFormatter.success(user_data)
    else:
        return ResponseFormatter.error('用戶不存在', 404, 'USER_NOT_FOUND')


@auth_bp.route('/profile', methods=['PUT'])
@token_required
@validate_json
def update_profile(current_user=None):
    """
    更新用戶資料
    
    請求體:
        {
            "phone": "optional"
        }
    
    返回:
        {
            "success": true,
            "message": "資料已更新",
            "data": { user_data }
        }
    """
    data = request.get_json()
    
    success, message, user_data = AuthService.update_user_profile(
        current_user.id,
        phone=data.get('phone')
    )
    
    if success:
        return ResponseFormatter.success(user_data, message)
    else:
        return ResponseFormatter.error(message, 400, 'UPDATE_FAILED')


@auth_bp.route('/change-password', methods=['POST'])
@token_required
@validate_json
def change_password(current_user=None):
    """
    更改密碼
    
    請求體:
        {
            "old_password": "old_password",
            "new_password": "new_password"
        }
    
    返回:
        {
            "success": true,
            "message": "密碼已更改"
        }
    """
    data = request.get_json()
    
    # 驗證必填字段
    if not all(k in data for k in ['old_password', 'new_password']):
        return ResponseFormatter.error('缺少必填字段', 400, 'MISSING_FIELDS')
    
    old_password = data.get('old_password', '')
    new_password = data.get('new_password', '')
    
    success, message = AuthService.change_password(current_user.id, old_password, new_password)
    
    if success:
        return ResponseFormatter.success(None, message)
    else:
        return ResponseFormatter.error(message, 400, 'PASSWORD_CHANGE_FAILED')

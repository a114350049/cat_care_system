# 貓咪照顧管理系統 - 自定義裝飾器
# 文件位置: backend/utils/decorators.py

from functools import wraps
from flask import request, current_app
from jwt import encode, decode, ExpiredSignatureError, InvalidTokenError
from utils.response import ResponseFormatter
from models.user import User
import os
from datetime import datetime, timedelta


def token_required(f):
    """JWT 認證裝飾器"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # 從請求頭中獲取 token
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]
            except IndexError:
                return ResponseFormatter.error('無效的授權格式', 401, 'INVALID_AUTH_FORMAT')
        
        if not token:
            return ResponseFormatter.error('缺少授權令牌', 401, 'MISSING_TOKEN')
        
        try:
            # 解碼 token
            secret_key = current_app.config.get('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
            data = decode(token, secret_key, algorithms=['HS256'])
            
            # 獲取用戶信息
            current_user = User.query.get(data['user_id'])
            
            if not current_user or not current_user.is_active:
                return ResponseFormatter.error('用戶不存在或已禁用', 401, 'INVALID_USER')
            
            # 將用戶信息傳遞給視圖函數
            kwargs['current_user'] = current_user
            
        except ExpiredSignatureError:
            return ResponseFormatter.error('令牌已過期', 401, 'TOKEN_EXPIRED')
        except InvalidTokenError:
            return ResponseFormatter.error('無效的令牌', 401, 'INVALID_TOKEN')
        except Exception as e:
            return ResponseFormatter.error(f'認證失敗: {str(e)}', 401, 'AUTH_ERROR')
        
        return f(*args, **kwargs)
    
    return decorated


def validate_json(f):
    """驗證請求是否為 JSON 格式"""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not request.is_json:
            return ResponseFormatter.error('請求必須為 JSON 格式', 400, 'INVALID_CONTENT_TYPE')
        return f(*args, **kwargs)
    
    return decorated


def validate_cat_ownership(f):
    """驗證用戶是否擁有該貓咪"""
    @wraps(f)
    def decorated(*args, **kwargs):
        from models.cat import Cat
        
        current_user = kwargs.get('current_user')
        cat_id = kwargs.get('cat_id') or request.view_args.get('cat_id')
        
        if not cat_id or not current_user:
            return ResponseFormatter.error('缺少必要信息', 400, 'MISSING_INFO')
        
        cat = Cat.query.get(cat_id)
        
        if not cat:
            return ResponseFormatter.error('貓咪不存在', 404, 'CAT_NOT_FOUND')
        
        if cat.user_id != current_user.id:
            return ResponseFormatter.error('您無法訪問此貓咪的信息', 403, 'FORBIDDEN')
        
        kwargs['cat'] = cat
        return f(*args, **kwargs)
    
    return decorated


def validate_pagination(f):
    """驗證分頁參數"""
    @wraps(f)
    def decorated(*args, **kwargs):
        try:
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 20, type=int)
            
            # 驗證參數
            if page < 1:
                page = 1
            if per_page < 1 or per_page > 100:
                per_page = 20
            
            kwargs['page'] = page
            kwargs['per_page'] = per_page
            
        except ValueError:
            return ResponseFormatter.error('無效的分頁參數', 400, 'INVALID_PAGINATION')
        
        return f(*args, **kwargs)
    
    return decorated


def generate_token(user_id):
    """生成 JWT token"""
    secret_key = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
    
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(days=30),
        'iat': datetime.utcnow()
    }
    
    token = encode(payload, secret_key, algorithm='HS256')
    return token

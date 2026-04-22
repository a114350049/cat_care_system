# 貓咪照顧管理系統 - 認證服務
# 文件位置: backend/services/auth_service.py

from models.user import User
from app import db
from utils.validators import DataValidator
from utils.decorators import generate_token


class AuthService:
    """認證服務"""
    
    @staticmethod
    def register(username, email, password, phone=None):
        """
        用戶註冊
        
        返回:
            (success, message, user_data)
        """
        # 驗證用戶名
        is_valid, msg = DataValidator.validate_username(username)
        if not is_valid:
            return False, msg, None
        
        # 驗證電子郵件
        is_valid, msg = DataValidator.validate_email(email)
        if not is_valid:
            return False, msg, None
        
        # 驗證密碼
        is_valid, msg = DataValidator.validate_password(password)
        if not is_valid:
            return False, msg, None
        
        # 檢查用戶是否已存在
        existing_user = User.query.filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        if existing_user:
            if existing_user.username == username:
                return False, '用戶名已被使用', None
            else:
                return False, '電子郵件已被使用', None
        
        try:
            # 創建新用戶
            user = User(
                username=username,
                email=email,
                phone=phone
            )
            user.set_password(password)
            
            db.session.add(user)
            db.session.commit()
            
            return True, '註冊成功', user.to_dict()
        
        except Exception as e:
            db.session.rollback()
            return False, f'註冊失敗: {str(e)}', None
    
    @staticmethod
    def login(username, password):
        """
        用戶登錄
        
        返回:
            (success, message, token, user_data)
        """
        # 查找用戶
        user = User.query.filter(
            (User.username == username) | (User.email == username)
        ).first()
        
        if not user:
            return False, '用戶名或密碼錯誤', None, None
        
        if not user.is_active:
            return False, '用戶已被禁用', None, None
        
        # 驗證密碼
        if not user.check_password(password):
            return False, '用戶名或密碼錯誤', None, None
        
        # 生成 token
        try:
            token = generate_token(user.id)
            return True, '登錄成功', token, user.to_dict()
        
        except Exception as e:
            return False, f'登錄失敗: {str(e)}', None, None
    
    @staticmethod
    def refresh_token(user_id):
        """
        刷新 Token
        
        返回:
            (success, message, new_token)
        """
        try:
            user = User.query.get(user_id)
            
            if not user or not user.is_active:
                return False, '用戶不存在或已禁用', None
            
            token = generate_token(user.id)
            return True, '令牌已刷新', token
        
        except Exception as e:
            return False, f'刷新失敗: {str(e)}', None
    
    @staticmethod
    def change_password(user_id, old_password, new_password):
        """
        更改密碼
        
        返回:
            (success, message)
        """
        user = User.query.get(user_id)
        
        if not user:
            return False, '用戶不存在'
        
        # 驗證舊密碼
        if not user.check_password(old_password):
            return False, '舊密碼錯誤'
        
        # 驗證新密碼
        is_valid, msg = DataValidator.validate_password(new_password)
        if not is_valid:
            return False, msg
        
        try:
            user.set_password(new_password)
            db.session.commit()
            return True, '密碼已更改'
        
        except Exception as e:
            db.session.rollback()
            return False, f'更改失敗: {str(e)}'
    
    @staticmethod
    def get_user_profile(user_id):
        """
        獲取用戶資料
        
        返回:
            user_data
        """
        user = User.query.get(user_id)
        
        if not user:
            return None
        
        return user.to_dict()
    
    @staticmethod
    def update_user_profile(user_id, **kwargs):
        """
        更新用戶資料
        
        返回:
            (success, message, user_data)
        """
        user = User.query.get(user_id)
        
        if not user:
            return False, '用戶不存在', None
        
        try:
            # 更新允許的字段
            allowed_fields = ['phone']
            
            for key, value in kwargs.items():
                if key in allowed_fields and value is not None:
                    if key == 'phone':
                        is_valid, msg = DataValidator.validate_phone(value)
                        if not is_valid:
                            return False, msg, None
                    
                    setattr(user, key, value)
            
            db.session.commit()
            return True, '資料已更新', user.to_dict()
        
        except Exception as e:
            db.session.rollback()
            return False, f'更新失敗: {str(e)}', None

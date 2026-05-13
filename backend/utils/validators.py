# 貓咪照顧管理系統 - 數據驗證器
# 文件位置: backend/utils/validators.py

import re
from datetime import datetime, date


class DataValidator:
    """數據驗證器"""
    
    @staticmethod
    def validate_username(username):
        """驗證用戶名"""
        if not username or len(username) < 2 or len(username) > 50:
            return False, '用戶名長度必須在 2-50 個字符之間'
        # 允許中文、英文、數字、底線、連字符
        if not re.match(r'^[一-鿿㐀-䶿a-zA-Z0-9_-]+$', username):
            return False, '用戶名只能包含中文、英文、數字、底線和連字符'
        return True, '正確'
    
    @staticmethod
    def validate_email(email):
        """驗證電子郵件"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, '無效的電子郵件格式'
        return True, '正確'
    
    @staticmethod
    def validate_password(password):
        """驗證密碼"""
        if not password or len(password) < 6:
            return False, '密碼長度必須至少 6 個字符'
        if len(password) > 100:
            return False, '密碼長度不能超過 100 個字符'
        return True, '正確'
    
    @staticmethod
    def validate_phone(phone):
        """驗證電話號碼"""
        if not phone:
            return True, '正確'  # 可選字段
        if not re.match(r'^[0-9\-+()]+$', phone) or len(phone) < 7:
            return False, '無效的電話號碼格式'
        return True, '正確'
    
    @staticmethod
    def validate_cat_name(name):
        """驗證貓咪名稱"""
        if not name or len(name) < 1 or len(name) > 100:
            return False, '貓咪名稱長度必須在 1-100 個字符之間'
        return True, '正確'
    
    @staticmethod
    def validate_feeding_amount(amount):
        """驗證進食量"""
        try:
            amount = float(amount)
            if amount <= 0 or amount > 1000:
                return False, '進食量必須在 0-1000 克之間'
            return True, '正確'
        except (ValueError, TypeError):
            return False, '進食量必須為數字'
    
    @staticmethod
    def validate_date(date_str, format='%Y-%m-%d'):
        """驗證日期格式"""
        try:
            datetime.strptime(date_str, format)
            return True, '正確'
        except ValueError:
            return False, f'無效的日期格式，應為 {format}'
    
    @staticmethod
    def validate_time(time_str, format='%H:%M:%S'):
        """驗證時間格式"""
        try:
            datetime.strptime(time_str, format)
            return True, '正確'
        except ValueError:
            return False, f'無效的時間格式，應為 {format}'
    
    @staticmethod
    def validate_score(score, min_val=0, max_val=100):
        """驗證評分"""
        try:
            score = int(score)
            if score < min_val or score > max_val:
                return False, f'評分必須在 {min_val}-{max_val} 之間'
            return True, '正確'
        except (ValueError, TypeError):
            return False, '評分必須為整數'
    
    @staticmethod
    def validate_weight(weight):
        """驗證體重"""
        try:
            weight = float(weight)
            if weight <= 0 or weight > 20:
                return False, '貓咪體重必須在 0-20 公斤之間'
            return True, '正確'
        except (ValueError, TypeError):
            return False, '體重必須為數字'
    
    @staticmethod
    def validate_gender(gender):
        """驗證性別"""
        if gender and gender not in ['M', 'F']:
            return False, '性別必須為 M（公貓）或 F（母貓）'
        return True, '正確'


class PaginationValidator:
    """分頁驗證器"""
    
    @staticmethod
    def validate_and_get_pagination(page=1, per_page=20, max_per_page=100):
        """驗證和獲取分頁參數"""
        try:
            page = max(1, int(page))
            per_page = min(max(1, int(per_page)), max_per_page)
        except (ValueError, TypeError):
            page = 1
            per_page = 20
        
        return page, per_page

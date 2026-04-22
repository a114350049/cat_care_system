# 貓咪照顧管理系統 - 統一響應格式
# 文件位置: backend/utils/response.py

from flask import jsonify
from datetime import datetime


class ResponseFormatter:
    """統一響應格式化器"""
    
    @staticmethod
    def success(data=None, message='成功', status_code=200):
        """成功響應"""
        response = {
            'success': True,
            'message': message,
            'timestamp': datetime.utcnow().isoformat(),
        }
        if data is not None:
            response['data'] = data
        return jsonify(response), status_code
    
    @staticmethod
    def error(error_message, status_code=400, error_code=None, details=None):
        """錯誤響應"""
        response = {
            'success': False,
            'message': error_message,
            'timestamp': datetime.utcnow().isoformat(),
        }
        if error_code:
            response['error_code'] = error_code
        if details:
            response['details'] = details
        return jsonify(response), status_code
    
    @staticmethod
    def paginated(items, total, page, per_page, message='獲取成功'):
        """分頁響應"""
        return jsonify({
            'success': True,
            'message': message,
            'timestamp': datetime.utcnow().isoformat(),
            'data': items,
            'pagination': {
                'total': total,
                'page': page,
                'per_page': per_page,
                'total_pages': (total + per_page - 1) // per_page
            }
        }), 200
    
    @staticmethod
    def created(data, message='創建成功'):
        """創建資源響應"""
        return ResponseFormatter.success(data, message, 201)
    
    @staticmethod
    def no_content(message='刪除成功'):
        """無內容響應"""
        return jsonify({
            'success': True,
            'message': message,
            'timestamp': datetime.utcnow().isoformat(),
        }), 204

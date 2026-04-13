# 響應格式化工具
# 文件位置: backend/utils/responses.py

from flask import jsonify

def success_response(data=None, message='success', status_code=200):
    """
    返回成功響應
    
    參數:
        data: 響應數據
        message: 成功信息
        status_code: HTTP 狀態碼
    
    返回:
        Flask JSON 響應
    """
    response = {
        'success': True,
        'message': message,
    }
    if data is not None:
        response['data'] = data
    
    return jsonify(response), status_code


def error_response(message='error', status_code=400, data=None):
    """
    返回錯誤響應
    
    參數:
        message: 錯誤信息
        status_code: HTTP 狀態碼
        data: 額外數據
    
    返回:
        Flask JSON 響應
    """
    response = {
        'success': False,
        'error': message,
        'status_code': status_code
    }
    if data is not None:
        response['data'] = data
    
    return jsonify(response), status_code


def paginated_response(items, total, page, per_page, status_code=200):
    """
    返回分頁響應
    
    參數:
        items: 數據列表
        total: 總數
        page: 當前頁
        per_page: 每頁數量
        status_code: HTTP 狀態碼
    
    返回:
        Flask JSON 響應
    """
    total_pages = (total + per_page - 1) // per_page
    
    response = {
        'success': True,
        'data': items,
        'pagination': {
            'total': total,
            'page': page,
            'per_page': per_page,
            'total_pages': total_pages,
            'has_next': page < total_pages,
            'has_prev': page > 1
        }
    }
    
    return jsonify(response), status_code

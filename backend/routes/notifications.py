# 貓咪照顧管理系統 - 通知 API 路由
# 文件位置: backend/routes/notifications.py

from flask import Blueprint, request
from utils.response import ResponseFormatter
from utils.decorators import token_required, validate_pagination
from services.notification_service import NotificationService

notifications_bp = Blueprint('notifications', __name__, url_prefix='/api/v1/notifications')


@notifications_bp.route('', methods=['GET'])
@token_required
@validate_pagination
def get_notifications(current_user=None, page=1, per_page=20):
    """
    獲取用戶的通知
    
    查詢參數:
        unread_only: 是否只獲取未讀 (true/false，默認 false)
    
    返回:
        {
            "success": true,
            "data": [ { notification }, ... ],
            "pagination": { ... }
        }
    """
    unread_only = request.args.get('unread_only', 'false').lower() == 'true'
    
    total, notifications = NotificationService.get_user_notifications(
        current_user.id,
        page=page,
        per_page=per_page,
        unread_only=unread_only
    )
    
    return ResponseFormatter.paginated(notifications, total, page, per_page, '獲取成功')


@notifications_bp.route('/unread-count', methods=['GET'])
@token_required
def get_unread_count(current_user=None):
    """
    獲取未讀通知數量
    
    返回:
        {
            "success": true,
            "data": {
                "unread_count": number
            }
        }
    """
    count = NotificationService.get_unread_count(current_user.id)
    
    return ResponseFormatter.success({'unread_count': count})


@notifications_bp.route('/<int:notification_id>/read', methods=['PUT'])
@token_required
def mark_as_read(notification_id, current_user=None):
    """
    標記通知為已讀
    
    返回:
        {
            "success": true,
            "message": "通知已標記為已讀"
        }
    """
    success, message = NotificationService.mark_as_read(notification_id)
    
    if success:
        return ResponseFormatter.success(None, message)
    else:
        return ResponseFormatter.error(message, 400, 'UPDATE_FAILED')


@notifications_bp.route('/mark-all-read', methods=['PUT'])
@token_required
def mark_all_read(current_user=None):
    """
    標記所有未讀通知為已讀
    
    返回:
        {
            "success": true,
            "message": "已標記 N 個通知為已讀"
        }
    """
    success, message = NotificationService.mark_all_as_read(current_user.id)
    
    if success:
        return ResponseFormatter.success(None, message)
    else:
        return ResponseFormatter.error(message, 400, 'UPDATE_FAILED')


@notifications_bp.route('/<int:notification_id>', methods=['DELETE'])
@token_required
def delete_notification(notification_id, current_user=None):
    """
    刪除通知
    
    返回:
        {
            "success": true,
            "message": "通知已刪除"
        }
    """
    success, message = NotificationService.delete_notification(notification_id)
    
    if success:
        return ResponseFormatter.no_content(message)
    else:
        return ResponseFormatter.error(message, 404, 'NOT_FOUND')

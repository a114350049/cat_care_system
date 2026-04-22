# 貓咪照顧管理系統 - 通知服務
# 文件位置: backend/services/notification_service.py

from models.notification import Notification
from models.user import User
from models.cat import Cat
from app import db
from datetime import datetime


class NotificationService:
    """通知服務"""
    
    @staticmethod
    def create_notification(user_id, cat_id, notification_type, title, message, severity='info'):
        """
        創建通知
        
        返回:
            (success, message, notification)
        """
        user = User.query.get(user_id)
        cat = Cat.query.get(cat_id)
        
        if not user or not cat:
            return False, '用戶或貓咪不存在', None
        
        try:
            notification = Notification(
                user_id=user_id,
                cat_id=cat_id,
                type=notification_type,
                title=title,
                message=message,
                severity=severity
            )
            
            db.session.add(notification)
            db.session.commit()
            
            return True, '通知已創建', notification.to_dict()
        
        except Exception as e:
            db.session.rollback()
            return False, f'創建失敗: {str(e)}', None
    
    @staticmethod
    def get_user_notifications(user_id, page=1, per_page=20, unread_only=False):
        """
        獲取用戶通知列表
        
        返回:
            (total, notifications)
        """
        query = Notification.query.filter_by(user_id=user_id)
        
        if unread_only:
            query = query.filter_by(is_read=False)
        
        total = query.count()
        
        notifications = query.order_by(
            Notification.created_at.desc()
        ).paginate(page=page, per_page=per_page).items
        
        return total, [n.to_dict() for n in notifications]
    
    @staticmethod
    def get_cat_notifications(cat_id, page=1, per_page=20):
        """獲取特定貓咪的通知"""
        query = Notification.query.filter_by(cat_id=cat_id)
        
        total = query.count()
        
        notifications = query.order_by(
            Notification.created_at.desc()
        ).paginate(page=page, per_page=per_page).items
        
        return total, [n.to_dict() for n in notifications]
    
    @staticmethod
    def mark_as_read(notification_id):
        """標記通知為已讀"""
        notification = Notification.query.get(notification_id)
        
        if not notification:
            return False, '通知不存在'
        
        try:
            notification.mark_as_read()
            return True, '通知已標記為已讀'
        
        except Exception as e:
            return False, f'操作失敗: {str(e)}'
    
    @staticmethod
    def mark_all_as_read(user_id):
        """標記用戶的所有未讀通知為已讀"""
        try:
            notifications = Notification.query.filter_by(
                user_id=user_id,
                is_read=False
            ).all()
            
            for notification in notifications:
                notification.mark_as_read()
            
            return True, f'已標記 {len(notifications)} 個通知為已讀'
        
        except Exception as e:
            db.session.rollback()
            return False, f'操作失敗: {str(e)}'
    
    @staticmethod
    def delete_notification(notification_id):
        """刪除通知"""
        notification = Notification.query.get(notification_id)
        
        if not notification:
            return False, '通知不存在'
        
        try:
            db.session.delete(notification)
            db.session.commit()
            return True, '通知已刪除'
        
        except Exception as e:
            db.session.rollback()
            return False, f'刪除失敗: {str(e)}'
    
    @staticmethod
    def delete_old_notifications(days=30):
        """刪除舊通知（超過 N 天）"""
        from datetime import datetime, timedelta
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        try:
            deleted_count = Notification.query.filter(
                Notification.created_at < cutoff_date
            ).delete()
            
            db.session.commit()
            
            return True, f'已刪除 {deleted_count} 個舊通知'
        
        except Exception as e:
            db.session.rollback()
            return False, f'操作失敗: {str(e)}'
    
    @staticmethod
    def get_unread_count(user_id):
        """獲取未讀通知數量"""
        count = Notification.query.filter_by(
            user_id=user_id,
            is_read=False
        ).count()
        
        return count

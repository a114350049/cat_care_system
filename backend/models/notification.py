# 貓咪照顧管理系統 - Notification 模型
# 文件位置: backend/models/notification.py

from app import db
from datetime import datetime

class Notification(db.Model):
    """通知模型"""
    
    __tablename__ = 'notifications'
    
    # 通知類型常量
    NOTIFICATION_TYPES = {
        'appetite_low': '進食不足',
        'appetite_high': '進食過多',
        'irregular_feeding': '進食不規律',
        'health_risk': '健康風險',
        'check_reminder': '檢查提醒',
        'daily_commentary': '日末評語'
    }
    
    # 嚴重程度常量
    SEVERITY_LEVELS = {
        'info': '信息',
        'warning': '警告',
        'danger': '危險'
    }
    
    # ==================== 字段 ====================
    id = db.Column(db.Integer, primary_key=True)
    cat_id = db.Column(db.Integer, db.ForeignKey('cats.id', ondelete='CASCADE'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # 通知內容
    type = db.Column(db.String(50), nullable=False)  # 通知類型
    title = db.Column(db.String(200), nullable=False)  # 標題
    message = db.Column(db.Text, nullable=False)  # 消息內容
    severity = db.Column(db.String(20), default='info')  # 嚴重程度: info/warning/danger
    
    # 狀態
    is_read = db.Column(db.Boolean, default=False, index=True)  # 是否已讀
    read_at = db.Column(db.DateTime)  # 閱讀時間
    
    # 時間戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # 複合索引
    __table_args__ = (
        db.Index('idx_cat_read', 'cat_id', 'is_read'),
        db.Index('idx_user_read', 'user_id', 'is_read'),
    )
    
    # ==================== 方法 ====================
    
    def mark_as_read(self):
        """標記為已讀"""
        if not self.is_read:
            self.is_read = True
            self.read_at = datetime.utcnow()
            db.session.commit()
    
    def to_dict(self):
        """轉換為字典"""
        return {
            'id': self.id,
            'cat_id': self.cat_id,
            'user_id': self.user_id,
            'type': self.type,
            'type_name': self.NOTIFICATION_TYPES.get(self.type, '未知'),
            'title': self.title,
            'message': self.message,
            'severity': self.severity,
            'severity_name': self.SEVERITY_LEVELS.get(self.severity, '未知'),
            'is_read': self.is_read,
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Notification id={self.id} type={self.type}>'

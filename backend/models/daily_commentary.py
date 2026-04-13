# 貓咪照顧管理系統 - DailyCommentary 模型 (新增功能)
# 文件位置: backend/models/daily_commentary.py

from app import db
from datetime import datetime

class DailyCommentary(db.Model):
    """日末評語模型 - 新增功能"""
    
    __tablename__ = 'daily_commentaries'
    
    # ==================== 字段 ====================
    id = db.Column(db.Integer, primary_key=True)
    cat_id = db.Column(db.Integer, db.ForeignKey('cats.id', ondelete='CASCADE'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    commentary_date = db.Column(db.Date, nullable=False, index=True)
    
    # 評語內容
    physical_summary = db.Column(db.String(200))  # 身體狀況評語
    psychological_summary = db.Column(db.String(200))  # 心理狀況評語
    feeding_comment = db.Column(db.String(150))  # 進食規律評語
    risk_warning = db.Column(db.String(200))  # 風險提示 (可選)
    suggestion = db.Column(db.String(150))  # 改善建議
    
    # 完整評語
    full_commentary = db.Column(db.Text, nullable=False)  # 完整擬人化評語
    
    # 發送信息
    in_app_sent = db.Column(db.Boolean, default=False)
    sms_sent = db.Column(db.Boolean, default=False)
    sms_phone = db.Column(db.String(20))  # 短信接收號碼
    in_app_sent_at = db.Column(db.DateTime)  # 應用內發送時間
    sms_sent_at = db.Column(db.DateTime)  # 短信發送時間
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 複合唯一鍵 - 每隻貓每天只有一條評語
    __table_args__ = (
        db.UniqueConstraint('cat_id', 'commentary_date', name='unique_cat_commentary_date'),
        db.Index('idx_user_date', 'user_id', 'commentary_date'),
    )
    
    # ==================== 關係 ====================
    user = db.relationship('User', backref='commentaries', foreign_keys=[user_id])
    
    # ==================== 方法 ====================
    
    def mark_in_app_sent(self):
        """標記應用內通知已發送"""
        self.in_app_sent = True
        self.in_app_sent_at = datetime.utcnow()
        db.session.commit()
    
    def mark_sms_sent(self):
        """標記短信已發送"""
        self.sms_sent = True
        self.sms_sent_at = datetime.utcnow()
        db.session.commit()
    
    def to_dict(self):
        """轉換為字典"""
        return {
            'id': self.id,
            'cat_id': self.cat_id,
            'user_id': self.user_id,
            'commentary_date': self.commentary_date.isoformat() if self.commentary_date else None,
            'physical_summary': self.physical_summary,
            'psychological_summary': self.psychological_summary,
            'feeding_comment': self.feeding_comment,
            'risk_warning': self.risk_warning,
            'suggestion': self.suggestion,
            'full_commentary': self.full_commentary,
            'in_app_sent': self.in_app_sent,
            'sms_sent': self.sms_sent,
            'in_app_sent_at': self.in_app_sent_at.isoformat() if self.in_app_sent_at else None,
            'sms_sent_at': self.sms_sent_at.isoformat() if self.sms_sent_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<DailyCommentary cat_id={self.cat_id} date={self.commentary_date}>'

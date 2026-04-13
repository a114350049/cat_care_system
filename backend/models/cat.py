# 貓咪照顧管理系統 - Cat 模型
# 文件位置: backend/models/cat.py

from app import db
from datetime import datetime

class Cat(db.Model):
    """貓咪模型"""
    
    __tablename__ = 'cats'
    
    # ==================== 字段 ====================
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    breed = db.Column(db.String(50))
    birth_date = db.Column(db.Date)
    weight = db.Column(db.Float)  # 體重 (kg)
    gender = db.Column(db.String(1))  # 'M' 或 'F'
    color = db.Column(db.String(50))
    health_conditions = db.Column(db.Text)  # 健康狀況備註
    is_active = db.Column(db.Boolean, default=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # ==================== 關係 ====================
    feeding_records = db.relationship('FeedingRecord', backref='cat', lazy='dynamic', cascade='all, delete-orphan')
    health_metrics = db.relationship('HealthMetrics', backref='cat', lazy='dynamic', cascade='all, delete-orphan')
    health_assessments = db.relationship('HealthAssessment', backref='cat', lazy='dynamic', cascade='all, delete-orphan')
    daily_commentaries = db.relationship('DailyCommentary', backref='cat', lazy='dynamic', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='cat', lazy='dynamic', cascade='all, delete-orphan')
    
    # ==================== 方法 ====================
    
    def get_age_years(self):
        """計算貓咪年齡 (年)"""
        if not self.birth_date:
            return None
        from datetime import date
        today = date.today()
        return (today.year - self.birth_date.year - 
                ((today.month, today.day) < (self.birth_date.month, self.birth_date.day)))
    
    def to_dict(self, include_related=False):
        """轉換為字典"""
        result = {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'breed': self.breed,
            'birth_date': self.birth_date.isoformat() if self.birth_date else None,
            'weight': self.weight,
            'gender': self.gender,
            'color': self.color,
            'health_conditions': self.health_conditions,
            'age_years': self.get_age_years(),
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_related:
            result['feeding_records_count'] = self.feeding_records.count()
            result['health_assessments_count'] = self.health_assessments.count()
            result['notifications_count'] = self.notifications.count()
        
        return result
    
    def __repr__(self):
        return f'<Cat {self.name}>'

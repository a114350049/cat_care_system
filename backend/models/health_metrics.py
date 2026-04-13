# 貓咪照顧管理系統 - HealthMetrics 模型
# 文件位置: backend/models/health_metrics.py

from app import db
from datetime import datetime

class HealthMetrics(db.Model):
    """健康指標模型"""
    
    __tablename__ = 'health_metrics'
    
    # ==================== 字段 ====================
    id = db.Column(db.Integer, primary_key=True)
    cat_id = db.Column(db.Integer, db.ForeignKey('cats.id', ondelete='CASCADE'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, index=True)
    
    # 進食指標
    daily_intake_grams = db.Column(db.Float)  # 每日進食量 (克)
    feeding_frequency = db.Column(db.Integer)  # 進食頻率 (次數)
    avg_feeding_time = db.Column(db.Time)  # 平均進食時間
    
    # 規律評分
    regularity_score = db.Column(db.Float, default=0)  # 進食規律評分 (0-100)
    intake_variation = db.Column(db.Float, default=0)  # 進食量變化 (%)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 複合唯一鍵
    __table_args__ = (
        db.UniqueConstraint('cat_id', 'date', name='unique_cat_date'),
    )
    
    # ==================== 方法 ====================
    
    def to_dict(self):
        """轉換為字典"""
        return {
            'id': self.id,
            'cat_id': self.cat_id,
            'date': self.date.isoformat() if self.date else None,
            'daily_intake_grams': self.daily_intake_grams,
            'feeding_frequency': self.feeding_frequency,
            'avg_feeding_time': self.avg_feeding_time.isoformat() if self.avg_feeding_time else None,
            'regularity_score': self.regularity_score,
            'intake_variation': self.intake_variation,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<HealthMetrics cat_id={self.cat_id} date={self.date}>'

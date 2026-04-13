# 貓咪照顧管理系統 - FeedingRecord 模型
# 文件位置: backend/models/feeding_record.py

from app import db
from datetime import datetime

class FeedingRecord(db.Model):
    """進食記錄模型"""
    
    __tablename__ = 'feeding_records'
    
    # 食物類型常量
    FOOD_TYPES = {
        'wet': '濕糧',
        'dry': '乾糧',
        'mixed': '混合',
        'treat': '零食',
        'other': '其他'
    }
    
    # ==================== 字段 ====================
    id = db.Column(db.Integer, primary_key=True)
    cat_id = db.Column(db.Integer, db.ForeignKey('cats.id', ondelete='CASCADE'), nullable=False, index=True)
    feeding_date = db.Column(db.Date, nullable=False, index=True)
    feeding_time = db.Column(db.Time, nullable=False)
    food_type = db.Column(db.String(20), nullable=False)  # wet/dry/mixed/treat/other
    amount_grams = db.Column(db.Float, nullable=False)  # 進食量 (克)
    food_brand = db.Column(db.String(100))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # 複合索引
    __table_args__ = (
        db.Index('idx_cat_date', 'cat_id', 'feeding_date'),
    )
    
    # ==================== 方法 ====================
    
    @staticmethod
    def get_daily_total(cat_id, date):
        """獲取某日進食總量"""
        records = FeedingRecord.query.filter_by(
            cat_id=cat_id,
            feeding_date=date
        ).all()
        return sum(r.amount_grams for r in records)
    
    @staticmethod
    def get_daily_frequency(cat_id, date):
        """獲取某日進食次數"""
        return FeedingRecord.query.filter_by(
            cat_id=cat_id,
            feeding_date=date
        ).count()
    
    def to_dict(self):
        """轉換為字典"""
        return {
            'id': self.id,
            'cat_id': self.cat_id,
            'feeding_date': self.feeding_date.isoformat() if self.feeding_date else None,
            'feeding_time': self.feeding_time.isoformat() if self.feeding_time else None,
            'food_type': self.food_type,
            'food_type_name': self.FOOD_TYPES.get(self.food_type, '未知'),
            'amount_grams': self.amount_grams,
            'food_brand': self.food_brand,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<FeedingRecord cat_id={self.cat_id} date={self.feeding_date}>'

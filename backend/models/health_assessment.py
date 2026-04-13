# 貓咪照顧管理系統 - HealthAssessment 模型
# 文件位置: backend/models/health_assessment.py

from app import db
from datetime import datetime

class HealthAssessment(db.Model):
    """健康評估模型"""
    
    __tablename__ = 'health_assessments'
    
    # 風險等級常量
    RISK_LEVELS = {
        'normal': '正常',
        'caution': '注意',
        'warning': '警告',
        'critical': '危急'
    }
    
    # ==================== 字段 ====================
    id = db.Column(db.Integer, primary_key=True)
    cat_id = db.Column(db.Integer, db.ForeignKey('cats.id', ondelete='CASCADE'), nullable=False, index=True)
    assessment_date = db.Column(db.Date, nullable=False, index=True)
    
    # 健康評分
    physical_score = db.Column(db.Integer, default=0)  # 身體健康評分 (0-100)
    psychological_score = db.Column(db.Integer, default=0)  # 心理健康評分 (0-100)
    overall_health_score = db.Column(db.Integer, default=0)  # 綜合健康評分 (0-100)
    
    # 風險評估
    risk_level = db.Column(db.String(20), default='normal')  # normal/caution/warning/critical
    risk_factors = db.Column(db.Text)  # 風險因素描述
    recommendations = db.Column(db.Text)  # 改善建議
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # ==================== 方法 ====================
    
    @staticmethod
    def get_risk_level(score):
        """根據評分獲取風險等級"""
        if score >= 70:
            return 'normal'
        elif score >= 50:
            return 'caution'
        elif score >= 30:
            return 'warning'
        else:
            return 'critical'
    
    def to_dict(self):
        """轉換為字典"""
        return {
            'id': self.id,
            'cat_id': self.cat_id,
            'assessment_date': self.assessment_date.isoformat() if self.assessment_date else None,
            'physical_score': self.physical_score,
            'psychological_score': self.psychological_score,
            'overall_health_score': self.overall_health_score,
            'risk_level': self.risk_level,
            'risk_level_name': self.RISK_LEVELS.get(self.risk_level, '未知'),
            'risk_factors': self.risk_factors,
            'recommendations': self.recommendations,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<HealthAssessment cat_id={self.cat_id} date={self.assessment_date} risk={self.risk_level}>'

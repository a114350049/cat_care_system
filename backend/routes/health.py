# 貓咪照顧管理系統 - 健康數據 API 路由
# 文件位置: backend/routes/health.py

from flask import Blueprint, request
from datetime import datetime, date, timedelta
from utils.response import ResponseFormatter
from utils.decorators import token_required, validate_pagination
from models.cat import Cat
from models.health_metrics import HealthMetrics
from models.health_assessment import HealthAssessment
from services.health_calculator import HealthCalculator

health_bp = Blueprint('health', __name__, url_prefix='/api/v1/health')


@health_bp.route('/metrics/<int:cat_id>', methods=['GET'])
@token_required
def get_health_metrics(cat_id, current_user=None):
    """
    獲取貓咪健康指標
    
    查詢參數:
        date: 日期 (YYYY-MM-DD，默認為今天)
    
    返回:
        {
            "success": true,
            "data": { health_metrics }
        }
    """
    # 驗證貓咪所有權
    cat = Cat.query.get(cat_id)
    if not cat or cat.user_id != current_user.id:
        return ResponseFormatter.error('貓咪不存在或無法訪問', 403, 'FORBIDDEN')
    
    date_str = request.args.get('date')
    date_obj = date.today()
    
    if date_str:
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return ResponseFormatter.error('日期格式無效 (應為 YYYY-MM-DD)', 400, 'INVALID_DATE')
    
    # 查詢或計算指標
    metrics = HealthMetrics.query.filter_by(cat_id=cat_id, date=date_obj).first()
    
    if not metrics:
        metrics = HealthCalculator.calculate_health_metrics(cat_id, date_obj)
    
    return ResponseFormatter.success(metrics.to_dict())


@health_bp.route('/assessment/<int:cat_id>', methods=['GET'])
@token_required
def get_health_assessment(cat_id, current_user=None):
    """
    獲取貓咪健康評估
    
    查詢參數:
        date: 日期 (YYYY-MM-DD，默認為今天)
    
    返回:
        {
            "success": true,
            "data": { health_assessment }
        }
    """
    # 驗證貓咪所有權
    cat = Cat.query.get(cat_id)
    if not cat or cat.user_id != current_user.id:
        return ResponseFormatter.error('貓咪不存在或無法訪問', 403, 'FORBIDDEN')
    
    date_str = request.args.get('date')
    date_obj = date.today()
    
    if date_str:
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return ResponseFormatter.error('日期格式無效 (應為 YYYY-MM-DD)', 400, 'INVALID_DATE')
    
    # 查詢或計算評估
    assessment = HealthAssessment.query.filter_by(cat_id=cat_id, assessment_date=date_obj).first()
    
    if not assessment:
        assessment = HealthCalculator.calculate_health_assessment(cat_id, date_obj)
    
    return ResponseFormatter.success(assessment.to_dict())


@health_bp.route('/trend/<int:cat_id>', methods=['GET'])
@token_required
@validate_pagination
def get_health_trend(cat_id, current_user=None, page=1, per_page=7):
    """
    獲取健康趨勢（最近 N 天）
    
    查詢參數:
        days: 天數 (默認為 7)
    
    返回:
        {
            "success": true,
            "data": [ { health_assessment }, ... ],
            "pagination": { ... }
        }
    """
    # 驗證貓咪所有權
    cat = Cat.query.get(cat_id)
    if not cat or cat.user_id != current_user.id:
        return ResponseFormatter.error('貓咪不存在或無法訪問', 403, 'FORBIDDEN')
    
    days = request.args.get('days', 7, type=int)
    days = max(1, min(days, 90))  # 限制 1-90 天
    
    assessments = HealthCalculator.get_health_trend(cat_id, days=days)
    
    assessment_data = [a.to_dict() for a in assessments]
    total = len(assessment_data)
    
    return ResponseFormatter.paginated(assessment_data, total, page, per_page, '獲取成功')

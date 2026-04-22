# 貓咪照顧管理系統 - 進食記錄 API 路由
# 文件位置: backend/routes/feeding.py

from flask import Blueprint, request
from datetime import datetime, date
from utils.response import ResponseFormatter
from utils.decorators import token_required, validate_json, validate_pagination
from utils.validators import DataValidator
from models.feeding_record import FeedingRecord
from models.cat import Cat
from app import db
from services.health_calculator import HealthCalculator

feeding_bp = Blueprint('feeding', __name__, url_prefix='/api/v1/feeding-records')


@feeding_bp.route('', methods=['POST'])
@token_required
@validate_json
def create_feeding_record(current_user=None):
    """
    創建進食記錄
    
    請求體:
        {
            "cat_id": 1,
            "feeding_date": "YYYY-MM-DD",
            "feeding_time": "HH:MM:SS",
            "food_type": "wet/dry/mixed/treat/other",
            "amount_grams": 50,
            "food_brand": "品牌",
            "notes": "備註"
        }
    
    返回:
        {
            "success": true,
            "data": { feeding_record }
        }
    """
    data = request.get_json()
    
    # 驗證必填字段
    required_fields = ['cat_id', 'feeding_date', 'feeding_time', 'food_type', 'amount_grams']
    if not all(k in data for k in required_fields):
        return ResponseFormatter.error('缺少必填字段', 400, 'MISSING_FIELDS')
    
    # 驗證貓咪所有權
    cat = Cat.query.get(data['cat_id'])
    if not cat or cat.user_id != current_user.id:
        return ResponseFormatter.error('貓咪不存在或無法訪問', 403, 'FORBIDDEN')
    
    # 驗證進食量
    is_valid, msg = DataValidator.validate_feeding_amount(data['amount_grams'])
    if not is_valid:
        return ResponseFormatter.error(msg, 400, 'INVALID_AMOUNT')
    
    # 驗證日期和時間
    is_valid, msg = DataValidator.validate_date(data['feeding_date'])
    if not is_valid:
        return ResponseFormatter.error(msg, 400, 'INVALID_DATE')
    
    is_valid, msg = DataValidator.validate_time(data['feeding_time'])
    if not is_valid:
        return ResponseFormatter.error(msg, 400, 'INVALID_TIME')
    
    try:
        record = FeedingRecord(
            cat_id=data['cat_id'],
            feeding_date=datetime.strptime(data['feeding_date'], '%Y-%m-%d').date(),
            feeding_time=datetime.strptime(data['feeding_time'], '%H:%M:%S').time(),
            food_type=data['food_type'],
            amount_grams=float(data['amount_grams']),
            food_brand=data.get('food_brand', '').strip(),
            notes=data.get('notes', '').strip()
        )
        
        db.session.add(record)
        db.session.commit()
        
        # 計算健康指標
        HealthCalculator.calculate_health_metrics(data['cat_id'], record.feeding_date)
        HealthCalculator.calculate_health_assessment(data['cat_id'], record.feeding_date)
        
        return ResponseFormatter.created(record.to_dict(), '進食記錄已創建')
    
    except Exception as e:
        db.session.rollback()
        return ResponseFormatter.error(f'創建失敗: {str(e)}', 400, 'CREATE_FAILED')


@feeding_bp.route('', methods=['GET'])
@token_required
@validate_pagination
def list_feeding_records(current_user=None, page=1, per_page=20):
    """
    獲取進食記錄
    
    查詢參數:
        cat_id: 貓咪 ID (必需)
        start_date: 開始日期 (YYYY-MM-DD)
        end_date: 結束日期 (YYYY-MM-DD)
    
    返回:
        {
            "success": true,
            "data": [ { feeding_record }, ... ],
            "pagination": { ... }
        }
    """
    cat_id = request.args.get('cat_id', type=int)
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if not cat_id:
        return ResponseFormatter.error('缺少 cat_id 參數', 400, 'MISSING_PARAM')
    
    # 驗證貓咪所有權
    cat = Cat.query.get(cat_id)
    if not cat or cat.user_id != current_user.id:
        return ResponseFormatter.error('貓咪不存在或無法訪問', 403, 'FORBIDDEN')
    
    # 構建查詢
    query = FeedingRecord.query.filter_by(cat_id=cat_id)
    
    if start_date:
        is_valid, msg = DataValidator.validate_date(start_date)
        if is_valid:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            query = query.filter(FeedingRecord.feeding_date >= start)
    
    if end_date:
        is_valid, msg = DataValidator.validate_date(end_date)
        if is_valid:
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            query = query.filter(FeedingRecord.feeding_date <= end)
    
    total = query.count()
    records = query.order_by(FeedingRecord.feeding_date.desc()).offset((page - 1) * per_page).limit(per_page).all()
    
    record_data = [r.to_dict() for r in records]
    
    return ResponseFormatter.paginated(record_data, total, page, per_page)


@feeding_bp.route('/<int:record_id>', methods=['DELETE'])
@token_required
def delete_feeding_record(record_id, current_user=None):
    """
    刪除進食記錄
    
    返回:
        {
            "success": true,
            "message": "進食記錄已刪除"
        }
    """
    record = FeedingRecord.query.get(record_id)
    
    if not record:
        return ResponseFormatter.error('進食記錄不存在', 404, 'RECORD_NOT_FOUND')
    
    # 驗證貓咪所有權
    cat = Cat.query.get(record.cat_id)
    if cat.user_id != current_user.id:
        return ResponseFormatter.error('您無法刪除此記錄', 403, 'FORBIDDEN')
    
    try:
        db.session.delete(record)
        db.session.commit()
        
        # 重新計算該日期的健康指標
        HealthCalculator.calculate_health_metrics(record.cat_id, record.feeding_date)
        HealthCalculator.calculate_health_assessment(record.cat_id, record.feeding_date)
        
        return ResponseFormatter.no_content('進食記錄已刪除')
    
    except Exception as e:
        db.session.rollback()
        return ResponseFormatter.error(f'刪除失敗: {str(e)}', 400, 'DELETE_FAILED')

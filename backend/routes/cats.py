# 貓咪照顧管理系統 - 貓咪 API 路由
# 文件位置: backend/routes/cats.py

from flask import Blueprint, request
from datetime import date, datetime
from utils.response import ResponseFormatter
from utils.decorators import token_required, validate_json, validate_pagination
from utils.validators import DataValidator
from models.cat import Cat
from models.user import User
from app import db

cats_bp = Blueprint('cats', __name__, url_prefix='/api/v1/cats')


@cats_bp.route('', methods=['POST'])
@token_required
@validate_json
def create_cat(current_user=None):
    """
    創建新貓咪
    
    請求體:
        {
            "name": "貓名",
            "breed": "品種",
            "birth_date": "YYYY-MM-DD",
            "weight": 5.0,
            "gender": "M/F",
            "color": "顏色",
            "health_conditions": "備註"
        }
    
    返回:
        {
            "success": true,
            "data": { cat_data }
        }
    """
    data = request.get_json()
    
    # 驗證必填字段
    if 'name' not in data:
        return ResponseFormatter.error('貓咪名稱不能為空', 400, 'MISSING_FIELD')
    
    name = data.get('name', '').strip()
    
    # 驗證名稱
    is_valid, msg = DataValidator.validate_cat_name(name)
    if not is_valid:
        return ResponseFormatter.error(msg, 400, 'INVALID_NAME')
    
    try:
        cat = Cat(
            user_id=current_user.id,
            name=name,
            breed=data.get('breed', '').strip(),
            weight=float(data.get('weight')) if data.get('weight') else None,
            gender=data.get('gender'),
            color=data.get('color', '').strip(),
            health_conditions=data.get('health_conditions', '').strip()
        )
        
        # 處理出生日期
        if data.get('birth_date'):
            is_valid, msg = DataValidator.validate_date(data.get('birth_date'))
            if is_valid:
                cat.birth_date = datetime.strptime(data.get('birth_date'), '%Y-%m-%d').date()
        
        db.session.add(cat)
        db.session.commit()
        
        return ResponseFormatter.created(cat.to_dict(), '貓咪已創建')
    
    except Exception as e:
        db.session.rollback()
        return ResponseFormatter.error(f'創建失敗: {str(e)}', 400, 'CREATE_FAILED')


@cats_bp.route('', methods=['GET'])
@token_required
@validate_pagination
def list_cats(current_user=None, page=1, per_page=20):
    """
    獲取用戶的所有貓咪
    
    返回:
        {
            "success": true,
            "data": [ { cat_data }, ... ],
            "pagination": { ... }
        }
    """
    query = Cat.query.filter_by(user_id=current_user.id, is_active=True)
    total = query.count()
    cats = query.offset((page - 1) * per_page).limit(per_page).all()
    
    cat_data = [cat.to_dict() for cat in cats]
    
    return ResponseFormatter.paginated(cat_data, total, page, per_page)


@cats_bp.route('/<int:cat_id>', methods=['GET'])
@token_required
def get_cat(cat_id, current_user=None):
    """
    獲取貓咪詳細信息
    
    返回:
        {
            "success": true,
            "data": { cat_data }
        }
    """
    cat = Cat.query.get(cat_id)
    
    if not cat:
        return ResponseFormatter.error('貓咪不存在', 404, 'CAT_NOT_FOUND')
    
    if cat.user_id != current_user.id:
        return ResponseFormatter.error('您無法訪問此貓咪', 403, 'FORBIDDEN')
    
    return ResponseFormatter.success(cat.to_dict(include_related=True))


@cats_bp.route('/<int:cat_id>', methods=['PUT'])
@token_required
@validate_json
def update_cat(cat_id, current_user=None):
    """
    更新貓咪信息
    
    請求體:
        {
            "name": "新名字",
            "weight": 5.5,
            ...
        }
    
    返回:
        {
            "success": true,
            "data": { cat_data }
        }
    """
    cat = Cat.query.get(cat_id)
    
    if not cat:
        return ResponseFormatter.error('貓咪不存在', 404, 'CAT_NOT_FOUND')
    
    if cat.user_id != current_user.id:
        return ResponseFormatter.error('您無法修改此貓咪', 403, 'FORBIDDEN')
    
    data = request.get_json()
    
    try:
        # 更新允許的字段
        allowed_fields = ['name', 'breed', 'weight', 'gender', 'color', 'health_conditions']
        
        for field in allowed_fields:
            if field in data and data[field] is not None:
                if field == 'name':
                    is_valid, msg = DataValidator.validate_cat_name(data[field])
                    if not is_valid:
                        return ResponseFormatter.error(msg, 400, 'INVALID_NAME')
                elif field == 'weight':
                    is_valid, msg = DataValidator.validate_weight(data[field])
                    if not is_valid:
                        return ResponseFormatter.error(msg, 400, 'INVALID_WEIGHT')
                elif field == 'gender':
                    is_valid, msg = DataValidator.validate_gender(data[field])
                    if not is_valid:
                        return ResponseFormatter.error(msg, 400, 'INVALID_GENDER')
                
                setattr(cat, field, data[field])
        
        db.session.commit()
        
        return ResponseFormatter.success(cat.to_dict(), '貓咪已更新')
    
    except Exception as e:
        db.session.rollback()
        return ResponseFormatter.error(f'更新失敗: {str(e)}', 400, 'UPDATE_FAILED')


@cats_bp.route('/<int:cat_id>', methods=['DELETE'])
@token_required
def delete_cat(cat_id, current_user=None):
    """
    刪除貓咪（軟刪除）
    
    返回:
        {
            "success": true,
            "message": "貓咪已刪除"
        }
    """
    cat = Cat.query.get(cat_id)
    
    if not cat:
        return ResponseFormatter.error('貓咪不存在', 404, 'CAT_NOT_FOUND')
    
    if cat.user_id != current_user.id:
        return ResponseFormatter.error('您無法刪除此貓咪', 403, 'FORBIDDEN')
    
    try:
        cat.is_active = False
        db.session.commit()
        
        return ResponseFormatter.no_content('貓咪已刪除')
    
    except Exception as e:
        db.session.rollback()
        return ResponseFormatter.error(f'刪除失敗: {str(e)}', 400, 'DELETE_FAILED')

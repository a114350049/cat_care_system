# 貓咪照顧管理系統 - 用戶 API 路由
# 文件位置: backend/routes/users.py

from flask import Blueprint, request
from utils.response import ResponseFormatter
from utils.decorators import token_required, validate_json, validate_pagination
from models.user import User
from models.cat import Cat

users_bp = Blueprint('users', __name__, url_prefix='/api/v1/users')


@users_bp.route('/<int:user_id>', methods=['GET'])
@token_required
def get_user(user_id, current_user=None):
    """
    獲取用戶信息（僅限本人或管理員）
    
    返回:
        {
            "success": true,
            "data": { user_data }
        }
    """
    if user_id != current_user.id:
        return ResponseFormatter.error('您只能查看自己的信息', 403, 'FORBIDDEN')
    
    user = User.query.get(user_id)
    
    if not user:
        return ResponseFormatter.error('用戶不存在', 404, 'USER_NOT_FOUND')
    
    return ResponseFormatter.success(user.to_dict())


@users_bp.route('/<int:user_id>/cats', methods=['GET'])
@token_required
@validate_pagination
def get_user_cats(user_id, current_user=None, page=1, per_page=20):
    """
    獲取用戶的所有貓咪
    
    返回:
        {
            "success": true,
            "data": [ { cat_data }, ... ],
            "pagination": { ... }
        }
    """
    if user_id != current_user.id:
        return ResponseFormatter.error('您只能查看自己的貓咪', 403, 'FORBIDDEN')
    
    user = User.query.get(user_id)
    
    if not user:
        return ResponseFormatter.error('用戶不存在', 404, 'USER_NOT_FOUND')
    
    # 查詢貓咪
    query = Cat.query.filter_by(user_id=user_id, is_active=True)
    total = query.count()
    cats = query.offset((page - 1) * per_page).limit(per_page).all()
    
    cat_data = [cat.to_dict() for cat in cats]
    
    return ResponseFormatter.paginated(cat_data, total, page, per_page, '獲取成功')


@users_bp.route('/<int:user_id>/stats', methods=['GET'])
@token_required
def get_user_stats(user_id, current_user=None):
    """
    獲取用戶統計信息
    
    返回:
        {
            "success": true,
            "data": {
                "total_cats": number,
                "total_feeding_records": number,
                ...
            }
        }
    """
    if user_id != current_user.id:
        return ResponseFormatter.error('您只能查看自己的統計', 403, 'FORBIDDEN')
    
    user = User.query.get(user_id)
    
    if not user:
        return ResponseFormatter.error('用戶不存在', 404, 'USER_NOT_FOUND')
    
    from models.feeding_record import FeedingRecord
    
    # 計算統計數據
    cats = Cat.query.filter_by(user_id=user_id, is_active=True).all()
    total_cats = len(cats)
    
    total_feeding_records = 0
    for cat in cats:
        total_feeding_records += FeedingRecord.query.filter_by(cat_id=cat.id).count()
    
    stats = {
        'total_cats': total_cats,
        'total_feeding_records': total_feeding_records,
        'cats': [cat.to_dict(include_related=True) for cat in cats]
    }
    
    return ResponseFormatter.success(stats)

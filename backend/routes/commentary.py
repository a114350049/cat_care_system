# 貓咪照顧管理系統 - 日末評語 API 路由
# 文件位置: backend/routes/commentary.py

from flask import Blueprint, request
from datetime import datetime, date, timedelta
from utils.response import ResponseFormatter
from utils.decorators import token_required, validate_pagination
from models.cat import Cat
from models.daily_commentary import DailyCommentary
from services.commentary_service import CommentaryService

commentary_bp = Blueprint('commentary', __name__, url_prefix='/api/v1/daily-commentaries')


@commentary_bp.route('/<int:cat_id>', methods=['GET'])
@token_required
@validate_pagination
def get_commentary_history(cat_id, current_user=None, page=1, per_page=7):
    """
    獲取貓咪的評語歷史
    
    查詢參數:
        days: 獲取最近的天數 (默認為 7)
    
    返回:
        {
            "success": true,
            "data": [ { daily_commentary }, ... ],
            "pagination": { ... }
        }
    """
    # 驗證貓咪所有權
    cat = Cat.query.get(cat_id)
    if not cat or cat.user_id != current_user.id:
        return ResponseFormatter.error('貓咪不存在或無法訪問', 403, 'FORBIDDEN')
    
    days = request.args.get('days', 7, type=int)
    days = max(1, min(days, 90))
    
    commentaries = CommentaryService.get_commentary_history(cat_id, days=days)
    
    total = len(commentaries)
    
    return ResponseFormatter.paginated(commentaries, total, page, per_page, '獲取成功')


@commentary_bp.route('/<int:cat_id>/today', methods=['GET'])
@token_required
def get_today_commentary(cat_id, current_user=None):
    """
    獲取貓咪的今日評語
    
    返回:
        {
            "success": true,
            "data": { daily_commentary }
        }
    """
    # 驗證貓咪所有權
    cat = Cat.query.get(cat_id)
    if not cat or cat.user_id != current_user.id:
        return ResponseFormatter.error('貓咪不存在或無法訪問', 403, 'FORBIDDEN')
    
    commentary_data = CommentaryService.get_daily_commentary(cat_id, date.today())
    
    if not commentary_data:
        return ResponseFormatter.error('今日還沒有評語', 404, 'NOT_FOUND')
    
    return ResponseFormatter.success(commentary_data)


@commentary_bp.route('/<int:cat_id>/generate', methods=['POST'])
@token_required
def generate_commentary(cat_id, current_user=None):
    """
    手動生成評語（管理員接口）
    
    返回:
        {
            "success": true,
            "message": "評語生成成功",
            "data": { daily_commentary }
        }
    """
    # 驗證貓咪所有權
    cat = Cat.query.get(cat_id)
    if not cat or cat.user_id != current_user.id:
        return ResponseFormatter.error('貓咪不存在或無法訪問', 403, 'FORBIDDEN')
    
    success, message, commentary_data = CommentaryService.generate_daily_commentary(
        cat_id,
        current_user.id,
        date.today()
    )
    
    if success:
        return ResponseFormatter.created(commentary_data, message)
    else:
        return ResponseFormatter.error(message, 400, 'GENERATE_FAILED')


@commentary_bp.route('/<int:commentary_id>/send', methods=['POST'])
@token_required
def resend_commentary(commentary_id, current_user=None):
    """
    重新發送評語通知
    
    請求體:
        {
            "channels": ["in_app", "sms"]  # 可選
        }
    
    返回:
        {
            "success": true,
            "message": "通知已發送"
        }
    """
    commentary = DailyCommentary.query.get(commentary_id)
    
    if not commentary:
        return ResponseFormatter.error('評語不存在', 404, 'NOT_FOUND')
    
    if commentary.user_id != current_user.id:
        return ResponseFormatter.error('您無法訪問此評語', 403, 'FORBIDDEN')
    
    data = request.get_json() if request.is_json else {}
    channels = data.get('channels', ['in_app'])
    
    success, message = CommentaryService.send_commentary_notification(commentary_id, channels)
    
    if success:
        return ResponseFormatter.success(None, message)
    else:
        return ResponseFormatter.error(message, 400, 'SEND_FAILED')


@commentary_bp.route('/<int:commentary_id>', methods=['DELETE'])
@token_required
def delete_commentary(commentary_id, current_user=None):
    """
    刪除評語
    
    返回:
        {
            "success": true,
            "message": "評語已刪除"
        }
    """
    from app import db
    
    commentary = DailyCommentary.query.get(commentary_id)
    
    if not commentary:
        return ResponseFormatter.error('評語不存在', 404, 'NOT_FOUND')
    
    if commentary.user_id != current_user.id:
        return ResponseFormatter.error('您無法刪除此評語', 403, 'FORBIDDEN')
    
    try:
        db.session.delete(commentary)
        db.session.commit()
        
        return ResponseFormatter.no_content('評語已刪除')
    
    except Exception as e:
        db.session.rollback()
        return ResponseFormatter.error(f'刪除失敗: {str(e)}', 400, 'DELETE_FAILED')

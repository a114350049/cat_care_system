# 貓咪照顧管理系統 - 日末評語 API 路由
# 文件位置: backend/routes/commentary.py

"""
日末評語相關的 API 端點

包括:
- GET /api/v1/daily-commentaries/{cat_id} - 獲取評語歷史
- GET /api/v1/daily-commentaries/{cat_id}/today - 獲取今天評語
- PUT /api/v1/daily-commentaries/{commentary_id}/resend - 重新發送
- DELETE /api/v1/daily-commentaries/{commentary_id} - 刪除評語
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, date, timedelta
from typing import Optional

# 假設這些模型已存在
# from models import DailyCommentary, Cat, User, Notification
# from services.commentary_service import DailyCommentaryService
# from utils.decorators import require_auth
# from utils.responses import success_response, error_response

commentary_bp = Blueprint('commentary', __name__, url_prefix='/api/v1')


# ============== 獲取日評語 ==============

@commentary_bp.route('/daily-commentaries/<int:cat_id>', methods=['GET'])
# @require_auth
def get_commentaries(cat_id):
    """
    獲取貓咪的日評語歷史
    
    查詢參數:
    - date: 特定日期 (YYYY-MM-DD)
    - start_date: 開始日期
    - end_date: 結束日期
    - limit: 數量限制 (默認30)
    - offset: 分頁偏移 (默認0)
    
    返回: 評語列表
    """
    try:
        # 獲取查詢參數
        date_str = request.args.get('date')
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        limit = request.args.get('limit', 30, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        # 驗證貓咪是否存在並屬於當前用戶
        # cat = Cat.query.get(cat_id)
        # if not cat:
        #     return error_response('貓咪不存在', 404)
        
        # 構建查詢
        # query = DailyCommentary.query.filter_by(cat_id=cat_id)
        
        # 如果指定了單個日期
        if date_str:
            query_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            # query = query.filter_by(commentary_date=query_date)
        # 如果指定了日期範圍
        elif start_date_str and end_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            # query = query.filter(
            #     DailyCommentary.commentary_date >= start_date,
            #     DailyCommentary.commentary_date <= end_date
            # )
        
        # 排序並分頁
        # commentaries = query.order_by(
        #     DailyCommentary.commentary_date.desc()
        # ).limit(limit).offset(offset).all()
        
        # 格式化響應
        commentaries_data = [
            {
                'commentary_id': c.commentary_id,
                'commentary_date': c.commentary_date.isoformat(),
                'physical_summary': c.physical_summary,
                'psychological_summary': c.psychological_summary,
                'feeding_comment': c.feeding_comment,
                'suggestion': c.suggestion,
                'full_commentary': c.full_commentary,
                'in_app_sent': c.in_app_sent,
                'sms_sent': c.sms_sent,
                'created_at': c.created_at.isoformat()
            }
            # for c in commentaries
        ]
        
        return success_response({
            'cat_id': cat_id,
            'total': len(commentaries_data),
            'commentaries': commentaries_data
        })
        
    except ValueError as e:
        return error_response(f'日期格式錯誤: {str(e)}', 400)
    except Exception as e:
        return error_response(f'查詢失敗: {str(e)}', 500)


@commentary_bp.route('/daily-commentaries/<int:cat_id>/today', methods=['GET'])
# @require_auth
def get_today_commentary(cat_id):
    """
    獲取貓咪今天的評語
    
    返回: 今天的評語 (如果存在)
    """
    try:
        today = date.today()
        
        # 查詢今天的評語
        # commentary = DailyCommentary.query.filter_by(
        #     cat_id=cat_id,
        #     commentary_date=today
        # ).first()
        
        # if not commentary:
        #     return error_response('今天還沒有評語', 404)
        
        commentary_data = {
            'commentary_id': 1,  # commentary.commentary_id
            'cat_id': cat_id,
            'commentary_date': today.isoformat(),
            'physical_summary': '小花今天胃口真好呢！進食量穩穩的，身體棒棒的！',
            'psychological_summary': '小花今天進食很規律，看起來心情賊好！',
            'feeding_comment': '今天一共進食了3次，每次都吃得香香的呢~',
            'suggestion': '繼續保持規律飲食，小花的身心健康都棒棒的！',
            'full_commentary': '(完整評語)',
            'in_app_sent': True,
            'sms_sent': True,
            'created_at': datetime.now().isoformat()
        }
        
        return success_response(commentary_data)
        
    except Exception as e:
        return error_response(f'查詢失敗: {str(e)}', 500)


# ============== 管理日評語 ==============

@commentary_bp.route('/daily-commentaries/<int:commentary_id>/resend', methods=['PUT'])
# @require_auth
def resend_commentary(commentary_id):
    """
    重新發送日評語
    
    請求體:
    {
        "channels": ["in_app", "sms"]  // 可選，默認全部
    }
    
    返回: 發送結果
    """
    try:
        data = request.get_json()
        channels = data.get('channels', ['in_app', 'sms']) if data else ['in_app', 'sms']
        
        # 查詢評語
        # commentary = DailyCommentary.query.get(commentary_id)
        # if not commentary:
        #     return error_response('評語不存在', 404)
        
        # 重新發送
        results = {}
        
        # if 'in_app' in channels:
        #     # 重新發送應用內通知
        #     results['in_app'] = 'success'
        
        # if 'sms' in channels:
        #     # 重新發送短信
        #     results['sms'] = 'success'
        
        return success_response({
            'commentary_id': commentary_id,
            'resend_results': results
        })
        
    except Exception as e:
        return error_response(f'發送失敗: {str(e)}', 500)


@commentary_bp.route('/daily-commentaries/<int:commentary_id>', methods=['DELETE'])
# @require_auth
def delete_commentary(commentary_id):
    """
    刪除日評語
    
    返回: 刪除結果
    """
    try:
        # 查詢評語
        # commentary = DailyCommentary.query.get(commentary_id)
        # if not commentary:
        #     return error_response('評語不存在', 404)
        
        # 刪除
        # db.session.delete(commentary)
        # db.session.commit()
        
        return success_response(
            {'message': '評語已刪除', 'commentary_id': commentary_id},
            status_code=204
        )
        
    except Exception as e:
        return error_response(f'刪除失敗: {str(e)}', 500)


# ============== 管理員接口 ==============

@commentary_bp.route('/admin/daily-commentaries/generate', methods=['POST'])
# @require_admin
def admin_generate_commentaries():
    """
    管理員手動觸發生成日評語（用於測試）
    
    返回: 生成結果
    """
    try:
        # 獲取所有活躍用戶和貓咪
        # users = User.query.filter_by(is_active=True).all()
        
        results = {
            'generated': 0,
            'failed': 0,
            'errors': []
        }
        
        # for user in users:
        #     cats = Cat.query.filter_by(user_id=user.id).all()
        #     for cat in cats:
        #         try:
        #             # 生成評語
        #             commentary = generate_commentary_for_cat(cat)
        #             results['generated'] += 1
        #         except Exception as e:
        #             results['failed'] += 1
        #             results['errors'].append(f'貓咪{cat.id}: {str(e)}')
        
        return success_response(results)
        
    except Exception as e:
        return error_response(f'生成失敗: {str(e)}', 500)


# ============== 輔助函數 ==============

def generate_commentary_for_cat(cat):
    """
    為貓咪生成日評語
    
    參數:
        cat: Cat 對象
    
    返回:
        DailyCommentary 對象
    """
    # from services.commentary_service import DailyCommentaryService
    # from models import HealthAssessment, FeedingRecord, DailyCommentary
    
    service = DailyCommentaryService()
    today = date.today()
    
    # 獲取今日健康評估
    # assessment = HealthAssessment.query.filter_by(
    #     cat_id=cat.id,
    #     assessment_date=today
    # ).first()
    
    # 如果沒有，則使用最新的評估
    # if not assessment:
    #     assessment = HealthAssessment.query.filter_by(
    #         cat_id=cat.id
    #     ).order_by(HealthAssessment.assessment_date.desc()).first()
    
    # 獲取進食記錄統計
    # feeding_records = FeedingRecord.query.filter_by(
    #     cat_id=cat.id,
    #     feeding_date=today
    # ).all()
    
    cat_data = {
        'cat_id': cat.id,
        'cat_name': cat.name,
        'physical_score': 85,  # assessment.physical_score if assessment else 50
        'psychological_score': 80,  # assessment.psychological_score if assessment else 50
        'feeding_frequency': 3,  # len(feeding_records)
        'regularity_score': 90  # 根據進食規律計算
    }
    
    commentary_content = service.generate_commentary(cat_data)
    
    # 創建評語記錄
    # commentary = DailyCommentary(
    #     cat_id=cat.id,
    #     user_id=cat.user_id,
    #     commentary_date=today,
    #     physical_summary=commentary_content['physical_summary'],
    #     psychological_summary=commentary_content['psychological_summary'],
    #     feeding_comment=commentary_content['feeding_comment'],
    #     suggestion=commentary_content['suggestion'],
    #     full_commentary=commentary_content['full_commentary'],
    #     sms_phone=cat.user.phone  # 從用戶信息獲取
    # )
    
    return commentary_content


# ============== 錯誤處理 ==============

@commentary_bp.errorhandler(404)
def not_found(e):
    return error_response('資源不存在', 404)


@commentary_bp.errorhandler(500)
def internal_error(e):
    return error_response('服務器內部錯誤', 500)


# ============== 模擬輔助函數 ==============

def success_response(data, status_code=200):
    """返回成功響應"""
    return jsonify({'success': True, 'data': data}), status_code


def error_response(message, status_code=400):
    """返回錯誤響應"""
    return jsonify({'success': False, 'error': message}), status_code

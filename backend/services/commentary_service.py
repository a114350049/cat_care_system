# 貓咪照顧管理系統 - 評語生成服務
# 文件位置: backend/services/commentary_service.py

import random
from datetime import datetime, date
from models.daily_commentary import DailyCommentary
from models.health_assessment import HealthAssessment
from models.cat import Cat
from models.user import User
from app import db


class CommentaryService:
    """日末評語服務"""
    
    # 評語模板庫
    PHYSICAL_TEMPLATES = {
        'excellent': [
            '今天胃口真好呢！進食量穩穩的，身體棒棒的！',
            '進食狀態超級穩定，身體健康指數爆表！',
            '今天吃得香香的，身體狀態一級棒！',
        ],
        'good': [
            '進食狀況不錯，身體狀態很穩定呢~',
            '今天的進食量適中，身體很健康！',
            '進食穩定，身體狀態保持得不錯~',
        ],
        'fair': [
            '今天食量比平時少了一些，要觀察一下呢！',
            '進食量有點波動，多注意一下營養喔~',
            '進食量不太穩定，建議調整一下飲食呢~',
        ],
        'poor': [
            '⚠️ 進食量明顯不足，需要關注喔',
            '⚠️ 進食異常，建議儘快就醫檢查',
            '⚠️ 進食狀況不佳，需要採取行動了',
        ]
    }
    
    PSYCHOLOGICAL_TEMPLATES = {
        'excellent': [
            '進食特別規律，看起來心情賊好！',
            '進食習慣超穩定，心理狀態棒棒的！',
            '今天進食很規律，心情開朗呢~',
        ],
        'good': [
            '進食比較規律，看起來心情不錯呢~',
            '進食習慣很穩定，心理狀態良好~',
            '進食規律，心情狀態維持得很好！',
        ],
        'fair': [
            '進食規律不太穩定，可能需要陪伴喔！',
            '進食有些不規律，建議多陪伴~',
            '進食規律波動，可能有些壓力呢~',
        ],
        'poor': [
            '⚠️ 進食規律特別不穩定，心理狀態需要關注',
            '⚠️ 進食行為異常，可能有心理壓力',
            '⚠️ 進食規律大亂，需要重點照顧喔',
        ]
    }
    
    FEEDING_TEMPLATES = {
        1: [
            '今天進食了 1 次，每次都吃得香香的呢~',
            '進食 1 次，吃得還不錯~',
        ],
        2: [
            '今天一共進食了 2 次，每次都吃得香香的呢~',
            '進食 2 次，規律得很好~',
        ],
        3: [
            '今天一共進食了 3 次，每次都吃得香香的呢~',
            '進食 3 次，頻率很正常呢~',
        ],
        4: [
            '今天一共進食了 4 次，進食頻率很穩定呢~',
            '進食 4 次，看起來很健康~',
        ]
    }
    
    SUGGESTION_TEMPLATES = {
        'excellent': [
            '繼續保持規律飲食，保持現在的狀態最好了！',
            '棒棒的！繼續保持健康的飲食習慣喔~',
            '太厲害了！保持現在的狀態，身心健康都棒棒的！',
        ],
        'good': [
            '保持現在的飲食習慣，再多陪伴一下就更好了~',
            '狀態不錯！建議繼續維持規律的進食時間~',
            '很好！再加油就能達到最佳狀態呢~',
        ],
        'fair': [
            '試試調整下進食時間或食物種類，多陪伴呢~',
            '建議增加互動時間，調整飲食習慣~',
            '需要多關注一下，調整飲食和生活方式喔~',
        ],
        'poor': [
            '⚠️ 情況有點嚴重，建議馬上聯繫獸醫喔',
            '⚠️ 需要立即採取行動，儘快就醫檢查',
            '⚠️ 健康狀況需要關注，請儘快諮詢專業人士',
        ]
    }
    
    @staticmethod
    def generate_daily_commentary(cat_id, user_id, date_obj=None):
        """
        生成每日評語
        
        返回:
            (success, message, commentary)
        """
        if date_obj is None:
            date_obj = date.today()
        
        try:
            # 獲取貓咪和用戶信息
            cat = Cat.query.get(cat_id)
            user = User.query.get(user_id)
            
            if not cat or not user:
                return False, '貓咪或用戶不存在', None
            
            # 獲取或生成健康評估
            assessment = HealthAssessment.query.filter_by(
                cat_id=cat_id,
                assessment_date=date_obj
            ).first()
            
            if not assessment:
                from services.health_calculator import HealthCalculator
                assessment = HealthCalculator.calculate_health_assessment(cat_id, date_obj)
            
            # 判斷評分等級
            overall_score = assessment.overall_health_score
            if overall_score >= 80:
                level = 'excellent'
            elif overall_score >= 60:
                level = 'good'
            elif overall_score >= 40:
                level = 'fair'
            else:
                level = 'poor'
            
            # 生成評語各部分
            physical_summary = random.choice(CommentaryService.PHYSICAL_TEMPLATES[level])
            psychological_summary = random.choice(CommentaryService.PSYCHOLOGICAL_TEMPLATES[level])
            
            # 獲取進食頻率
            from models.feeding_record import FeedingRecord
            feeding_frequency = FeedingRecord.query.filter_by(
                cat_id=cat_id,
                feeding_date=date_obj
            ).count()
            
            # 根據頻率選擇進食評語模板
            freq_key = min(feeding_frequency, 4)  # 最多 4 次
            if freq_key in CommentaryService.FEEDING_TEMPLATES:
                feeding_comment = random.choice(CommentaryService.FEEDING_TEMPLATES[freq_key])
            else:
                feeding_comment = f'今天進食了 {feeding_frequency} 次~'
            
            # 生成建議
            suggestion = random.choice(CommentaryService.SUGGESTION_TEMPLATES[level])
            
            # 生成風險警告（如果需要）
            risk_warning = None
            if level in ['fair', 'poor']:
                risk_warning = assessment.risk_factors
            
            # 組合完整評語
            full_commentary = CommentaryService._format_full_commentary(
                cat.name,
                date_obj,
                physical_summary,
                psychological_summary,
                feeding_comment,
                risk_warning,
                suggestion,
                assessment.physical_score,
                assessment.psychological_score
            )
            
            # 創建或更新評語
            commentary = DailyCommentary.query.filter_by(
                cat_id=cat_id,
                commentary_date=date_obj
            ).first()
            
            if not commentary:
                commentary = DailyCommentary(
                    cat_id=cat_id,
                    user_id=user_id,
                    commentary_date=date_obj
                )
            
            commentary.physical_summary = physical_summary
            commentary.psychological_summary = psychological_summary
            commentary.feeding_comment = feeding_comment
            commentary.risk_warning = risk_warning
            commentary.suggestion = suggestion
            commentary.full_commentary = full_commentary
            
            db.session.add(commentary)
            db.session.commit()
            
            return True, '評語生成成功', commentary.to_dict()
        
        except Exception as e:
            db.session.rollback()
            return False, f'評語生成失敗: {str(e)}', None
    
    @staticmethod
    def _format_full_commentary(cat_name, date_obj, physical_summary, psychological_summary, 
                                feeding_comment, risk_warning, suggestion, 
                                physical_score, psychological_score):
        """格式化完整評語"""
        
        commentary_lines = [
            f'🌟 {cat_name} 的今日健康評語 🐱',
            f'📅 日期：{date_obj.isoformat()}',
            '',
            '💪 身體狀況',
            physical_summary,
            '',
            '😊 心理狀況',
            psychological_summary,
            '',
            '🍽️  進食規律',
            feeding_comment,
        ]
        
        if risk_warning:
            commentary_lines.extend([
                '',
                '⚠️ 風險提示',
                risk_warning,
            ])
        
        commentary_lines.extend([
            '',
            '💡 今日建議',
            suggestion,
            '',
            f'📊 評分：身體 {physical_score}/100 | 心理 {psychological_score}/100',
        ])
        
        return '\n'.join(commentary_lines)
    
    @staticmethod
    def get_daily_commentary(cat_id, date_obj=None):
        """獲取某日評語"""
        if date_obj is None:
            date_obj = date.today()
        
        commentary = DailyCommentary.query.filter_by(
            cat_id=cat_id,
            commentary_date=date_obj
        ).first()
        
        if not commentary:
            return None
        
        return commentary.to_dict()
    
    @staticmethod
    def get_commentary_history(cat_id, days=7):
        """獲取評語歷史（最近 N 天）"""
        from datetime import timedelta
        
        start_date = date.today() - timedelta(days=days-1)
        end_date = date.today()
        
        commentaries = DailyCommentary.query.filter(
            DailyCommentary.cat_id == cat_id,
            DailyCommentary.commentary_date >= start_date,
            DailyCommentary.commentary_date <= end_date
        ).order_by(DailyCommentary.commentary_date.desc()).all()
        
        return [c.to_dict() for c in commentaries]
    
    @staticmethod
    def send_commentary_notification(commentary_id, channels=['in_app']):
        """
        發送評語通知
        
        channels: ['in_app', 'sms']
        """
        commentary = DailyCommentary.query.get(commentary_id)
        
        if not commentary:
            return False, '評語不存在'
        
        try:
            if 'in_app' in channels:
                commentary.mark_in_app_sent()
            
            if 'sms' in channels:
                # SMS 發送邏輯（待實現）
                commentary.mark_sms_sent()
            
            return True, '通知已發送'
        
        except Exception as e:
            return False, f'發送失敗: {str(e)}'

# 貓咪照顧管理系統 - Celery 定時任務
# 文件位置: backend/tasks/celery_tasks.py

from celery import Celery
from celery.schedules import crontab
from app import create_app
import os
from datetime import date

# 創建 Celery 應用
celery_app = Celery(__name__)

# 加載配置
app = create_app(os.getenv('FLASK_ENV', 'development'))
celery_app.config_from_object(app.config)

# 定時任務配置
celery_app.conf.beat_schedule = {
    # 每天 21:00 (晚上 9 點) 生成日末評語
    'generate-daily-commentary': {
        'task': 'tasks.celery_tasks.generate_daily_commentaries',
        'schedule': crontab(hour=21, minute=0),
    },
    # 每天 22:00 發送評語通知
    'send-daily-commentaries': {
        'task': 'tasks.celery_tasks.send_daily_commentary_notifications',
        'schedule': crontab(hour=22, minute=0),
    },
    # 每週清理舊通知 (每週日 02:00)
    'cleanup-old-notifications': {
        'task': 'tasks.celery_tasks.cleanup_old_notifications',
        'schedule': crontab(day_of_week=0, hour=2, minute=0),
    },
}


@celery_app.task
def generate_daily_commentaries():
    """
    生成所有貓咪的日末評語
    
    執行時間：每天 21:00
    """
    with app.app_context():
        from models.cat import Cat
        from models.user import User
        from services.commentary_service import CommentaryService
        import logging
        
        logger = logging.getLogger(__name__)
        
        try:
            today = date.today()
            users = User.query.filter_by(is_active=True).all()
            
            generated_count = 0
            error_count = 0
            
            for user in users:
                cats = Cat.query.filter_by(user_id=user.id, is_active=True).all()
                
                for cat in cats:
                    try:
                        success, message, _ = CommentaryService.generate_daily_commentary(
                            cat.id,
                            user.id,
                            today
                        )
                        
                        if success:
                            generated_count += 1
                            logger.info(f'成功為貓咪 {cat.name} 生成評語')
                        else:
                            error_count += 1
                            logger.error(f'為貓咪 {cat.name} 生成評語失敗: {message}')
                    
                    except Exception as e:
                        error_count += 1
                        logger.error(f'生成評語出錯: {str(e)}')
            
            logger.info(f'每日評語生成完成: {generated_count} 成功, {error_count} 失敗')
            
            return {
                'status': 'success',
                'generated_count': generated_count,
                'error_count': error_count
            }
        
        except Exception as e:
            logger.error(f'評語生成任務失敗: {str(e)}')
            return {
                'status': 'error',
                'message': str(e)
            }


@celery_app.task
def send_daily_commentary_notifications():
    """
    發送評語通知
    
    執行時間：每天 22:00
    """
    with app.app_context():
        from models.daily_commentary import DailyCommentary
        from services.commentary_service import CommentaryService
        import logging
        
        logger = logging.getLogger(__name__)
        
        try:
            today = date.today()
            
            # 查詢今天未發送的評語
            commentaries = DailyCommentary.query.filter_by(
                commentary_date=today,
                in_app_sent=False
            ).all()
            
            sent_count = 0
            
            for commentary in commentaries:
                try:
                    # 發送應用內通知和短信
                    success, message = CommentaryService.send_commentary_notification(
                        commentary.id,
                        channels=['in_app', 'sms']
                    )
                    
                    if success:
                        sent_count += 1
                        logger.info(f'成功發送評語通知 ID: {commentary.id}')
                    else:
                        logger.error(f'發送評語通知失敗 ID: {commentary.id}, 原因: {message}')
                
                except Exception as e:
                    logger.error(f'發送通知出錯: {str(e)}')
            
            logger.info(f'評語通知發送完成: {sent_count} 已發送')
            
            return {
                'status': 'success',
                'sent_count': sent_count
            }
        
        except Exception as e:
            logger.error(f'評語通知發送任務失敗: {str(e)}')
            return {
                'status': 'error',
                'message': str(e)
            }


@celery_app.task
def cleanup_old_notifications():
    """
    清理舊通知
    
    執行時間：每週日 02:00
    """
    with app.app_context():
        from services.notification_service import NotificationService
        import logging
        
        logger = logging.getLogger(__name__)
        
        try:
            success, message = NotificationService.delete_old_notifications(days=30)
            
            logger.info(f'清理舊通知: {message}')
            
            return {
                'status': 'success' if success else 'error',
                'message': message
            }
        
        except Exception as e:
            logger.error(f'清理舊通知任務失敗: {str(e)}')
            return {
                'status': 'error',
                'message': str(e)
            }


@celery_app.task(bind=True)
def debug_task(self):
    """調試任務"""
    print(f'Request: {self.request!r}')

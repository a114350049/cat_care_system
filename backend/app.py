# 貓咪照顧管理系統 - Flask 應用主文件
# 文件位置: backend/app.py

import os
import logging
from datetime import datetime
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS

# 初始化擴展
db = SQLAlchemy()
migrate = Migrate()

# 配置日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def create_app(config_name=None):
    """
    應用工廠函數
    
    參數:
        config_name: 配置名稱 (development/testing/production)
    
    返回:
        Flask 應用實例
    """
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    app = Flask(__name__)
    
    # 1. 加載配置
    load_config(app, config_name)
    
    # 2. 初始化擴展
    db.init_app(app)
    migrate.init_app(app, db)
    
    # 2.5. 配置 CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:5173", "http://localhost:3000", "*"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"],
            "supports_credentials": True
        }
    })
    
    with app.app_context():
        # 3. 導入模型
        import_models()
        
        # 4. 創建表
        db.create_all()
    
    # 5. 註冊藍圖
    register_blueprints(app)
    
    # 6. 註冊錯誤處理器
    register_error_handlers(app)
    
    # 7. 註冊應用命令
    register_cli_commands(app)
    
    # 8. 註冊首頁路由
    @app.route('/api/v1/health', methods=['GET'])
    def health_check():
        """健康檢查端點"""
        return jsonify({
            'success': True,
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'version': '1.0.0'
        }), 200
    
    @app.route('/api/v1', methods=['GET'])
    def api_info():
        """API 信息"""
        return jsonify({
            'success': True,
            'data': {
                'name': '貓咪照顧管理系統 API',
                'version': '1.0.0',
                'description': '基於進食規律的貓咪健康監測系統',
                'endpoints': {
                    'health': '/api/v1/health',
                    'auth': '/api/v1/auth',
                    'users': '/api/v1/users',
                    'cats': '/api/v1/cats',
                    'feeding': '/api/v1/feeding-records',
                    'health_metrics': '/api/v1/health-metrics',
                    'health_assessments': '/api/v1/health-assessments',
                    'daily_commentaries': '/api/v1/daily-commentaries',
                    'notifications': '/api/v1/notifications'
                }
            }
        }), 200
    
    logger.info(f'應用已初始化 (環境: {config_name})')
    
    return app


def load_config(app, config_name):
    """加載應用配置"""
    from config import config
    
    if config_name not in config:
        config_name = 'development'
    
    app.config.from_object(config[config_name])
    logger.info(f'已加載配置: {config_name}')


def import_models():
    """導入所有模型"""
    try:
        from models.user import User
        from models.cat import Cat
        from models.feeding_record import FeedingRecord
        from models.health_metrics import HealthMetrics
        from models.health_assessment import HealthAssessment
        from models.daily_commentary import DailyCommentary
        from models.notification import Notification
        logger.info('模型導入成功')
    except Exception as e:
        logger.error(f'模型導入失敗: {str(e)}')
        raise


def register_blueprints(app):
    """註冊所有藍圖"""
    try:
        # 導入藍圖
        from routes.auth import auth_bp
        from routes.users import users_bp
        from routes.cats import cats_bp
        from routes.feeding import feeding_bp
        from routes.health import health_bp
        from routes.commentary import commentary_bp
        from routes.notifications import notifications_bp
        
        # 註冊藍圖
        app.register_blueprint(auth_bp)
        app.register_blueprint(users_bp)
        app.register_blueprint(cats_bp)
        app.register_blueprint(feeding_bp)
        app.register_blueprint(health_bp)
        app.register_blueprint(commentary_bp)
        app.register_blueprint(notifications_bp)
        
        logger.info('藍圖註冊成功')
    except Exception as e:
        logger.error(f'藍圖註冊失敗: {str(e)}')
        # 不拋出異常，因為某些藍圖可能還未實現


def register_error_handlers(app):
    """註冊錯誤處理器"""
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'success': False,
            'error': '請求格式錯誤',
            'status_code': 400
        }), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            'success': False,
            'error': '未授權',
            'status_code': 401
        }), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            'success': False,
            'error': '禁止訪問',
            'status_code': 403
        }), 403
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'success': False,
            'error': '資源不存在',
            'status_code': 404
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f'服務器錯誤: {str(error)}')
        return jsonify({
            'success': False,
            'error': '服務器內部錯誤',
            'status_code': 500
        }), 500
    
    logger.info('錯誤處理器註冊成功')


def register_cli_commands(app):
    """註冊 CLI 命令"""
    
    @app.cli.command()
    def init_db():
        """初始化數據庫"""
        db.create_all()
        logger.info('數據庫已初始化')
        print('✅ 數據庫已初始化')
    
    @app.cli.command()
    def drop_db():
        """刪除所有表"""
        if input('確認刪除所有表? (yes/no): ').lower() == 'yes':
            db.drop_all()
            logger.info('數據庫已清空')
            print('✅ 數據庫已清空')
        else:
            print('❌ 已取消')
    

if __name__ == '__main__':
    app = create_app()
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )

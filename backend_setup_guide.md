# 貓咪照顧管理系統 - 後端項目配置和初始化

## 項目結構

```
backend/
├── app.py                          # Flask 應用主文件
├── config.py                       # 配置文件
├── requirements.txt                # Python 依賴
├── .env                           # 環境變量 (git ignore)
│
├── models/
│   ├── __init__.py
│   ├── user.py                    # User 模型
│   ├── cat.py                     # Cat 模型
│   ├── feeding_record.py          # FeedingRecord 模型
│   ├── health_metrics.py          # HealthMetrics 模型
│   ├── health_assessment.py       # HealthAssessment 模型
│   ├── daily_commentary.py        # DailyCommentary 模型（新增）
│   └── notification.py            # Notification 模型
│
├── routes/
│   ├── __init__.py
│   ├── auth.py                    # 用戶認證路由
│   ├── users.py                   # 用戶管理路由
│   ├── cats.py                    # 貓咪管理路由
│   ├── feeding.py                 # 進食管理路由
│   ├── health.py                  # 健康管理路由
│   ├── commentary.py              # 評語管理路由（新增）
│   └── notifications.py           # 通知管理路由
│
├── services/
│   ├── __init__.py
│   ├── user_service.py            # 用戶業務邏輯
│   ├── cat_service.py             # 貓咪業務邏輯
│   ├── feeding_service.py         # 進食業務邏輯
│   ├── health_service.py          # 健康評估邏輯
│   ├── commentary_service.py      # 評語生成邏輯（新增）
│   ├── notification_service.py    # 通知邏輯
│   └── analytics_service.py       # 數據分析邏輯
│
├── utils/
│   ├── __init__.py
│   ├── decorators.py              # 自定義裝飾器
│   ├── responses.py               # 響應格式化
│   ├── validators.py              # 數據驗證
│   ├── errors.py                  # 自定義異常
│   └── constants.py               # 常量定義
│
├── tasks/
│   ├── __init__.py
│   ├── celery_app.py              # Celery 配置
│   ├── scheduled_tasks.py         # 定時任務
│   └── background_tasks.py        # 後台任務
│
├── migrations/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/                  # 數據庫遷移文件
│
├── tests/
│   ├── __init__.py
│   ├── test_users.py
│   ├── test_cats.py
│   ├── test_feeding.py
│   ├── test_health.py
│   └── test_commentary.py
│
└── logs/
    └── app.log                    # 應用日誌
```

## 核心文件內容

### 1. requirements.txt

```
Flask==2.3.0
Flask-SQLAlchemy==3.0.5
Flask-Migrate==4.0.4
python-dotenv==1.0.0
Werkzeug==2.3.0
SQLAlchemy==2.0.0
Celery==5.2.0
redis==4.5.0
requests==2.31.0
PyJWT==2.8.0
python-dateutil==2.8.2
pytz==2023.3
```

### 2. config.py

```python
import os
from datetime import timedelta

class Config:
    """基礎配置"""
    # 應用配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = False
    TESTING = False
    
    # 數據庫配置
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'sqlite:///cat_care.db'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # JWT 配置
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=30)
    
    # Celery 配置
    CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0')
    CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
    
    # 應用設置
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = True
    
    # 評語配置
    COMMENTARY_CONFIG = {
        'ENABLED': True,
        'GENERATION_TIME': '21:00',
        'TIMEZONE': 'Asia/Taipei',
        'CHANNELS': ['in_app', 'sms'],
        'SMS_CHARACTER_LIMIT': 160,
        'RETENTION_DAYS': 365,
        'MAX_RETRIES': 3,
    }
    
    # 短信配置（模擬）
    SMS_CONFIG = {
        'PROVIDER': 'mock',  # 'aliyun', 'tencent', 'mock'
        'MOCK_MODE': True,
        'API_KEY': os.getenv('SMS_API_KEY', ''),
        'API_SECRET': os.getenv('SMS_API_SECRET', ''),
    }

class DevelopmentConfig(Config):
    """開發配置"""
    DEBUG = True
    SQLALCHEMY_ECHO = True

class TestingConfig(Config):
    """測試配置"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

class ProductionConfig(Config):
    """生產配置"""
    DEBUG = False
    TESTING = False

# 配置字典
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
```

### 3. .env (環境變量模板)

```
# Flask 配置
FLASK_ENV=development
FLASK_APP=app.py
SECRET_KEY=your-secret-key-here

# 數據庫
DATABASE_URL=sqlite:///cat_care.db

# JWT
JWT_SECRET_KEY=your-jwt-secret-key

# Redis (用於 Celery)
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# 短信服務
SMS_PROVIDER=mock
SMS_API_KEY=
SMS_API_SECRET=
```

### 4. app.py (應用工廠)

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import os

db = SQLAlchemy()
migrate = Migrate()

def create_app(config_name='development'):
    """應用工廠函數"""
    app = Flask(__name__)
    
    # 加載配置
    from config import config
    app.config.from_object(config[config_name])
    
    # 初始化擴展
    db.init_app(app)
    migrate.init_app(app, db)
    
    # 註冊模型
    with app.app_context():
        from models import (
            User, Cat, FeedingRecord, HealthMetrics,
            HealthAssessment, DailyCommentary, Notification
        )
        
        # 創建表
        db.create_all()
    
    # 註冊藍圖
    register_blueprints(app)
    
    # 錯誤處理
    register_error_handlers(app)
    
    # 初始化任務
    init_tasks(app)
    
    return app

def register_blueprints(app):
    """註冊所有藍圖"""
    from routes import auth_bp, users_bp, cats_bp, feeding_bp
    from routes import health_bp, commentary_bp, notifications_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(cats_bp)
    app.register_blueprint(feeding_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(commentary_bp)
    app.register_blueprint(notifications_bp)

def register_error_handlers(app):
    """註冊錯誤處理"""
    from utils.errors import APIError
    from utils.responses import error_response
    
    @app.errorhandler(APIError)
    def handle_api_error(error):
        return error_response(error.message, error.status_code)
    
    @app.errorhandler(404)
    def handle_not_found(error):
        return error_response('資源不存在', 404)
    
    @app.errorhandler(500)
    def handle_internal_error(error):
        return error_response('服務器內部錯誤', 500)

def init_tasks(app):
    """初始化後台任務"""
    from tasks.scheduled_tasks import init_celery_beat
    init_celery_beat(app)

if __name__ == '__main__':
    app = create_app(os.getenv('FLASK_ENV', 'development'))
    app.run(host='0.0.0.0', port=5000, debug=True)
```

## 安裝與運行

### 安裝依賴

```bash
cd backend
pip install -r requirements.txt
```

### 初始化數據庫

```bash
# 創建遷移文件夾
flask db init

# 創建第一次遷移
flask db migrate -m "Initial migration"

# 執行遷移
flask db upgrade
```

### 運行應用

```bash
# 開發模式
python app.py

# 或使用 Flask CLI
flask run
```

### 運行 Celery (可選)

```bash
# Worker
celery -A tasks.celery_app worker --loglevel=info

# Beat (定時任務)
celery -A tasks.celery_app beat --loglevel=info
```

## 下一步

1. 創建所有模型文件
2. 創建服務層代碼
3. 創建路由層代碼
4. 編寫測試用例
5. 集成 Celery 任務

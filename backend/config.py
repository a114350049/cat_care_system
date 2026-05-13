# 貓咪照顧管理系統 - 配置文件
# 文件位置: backend/config.py

import os
from datetime import timedelta

class Config:
    """
    基礎配置類 - 所有配置的基類
    """
    # ==================== Flask 配置 ====================
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = False
    TESTING = False
    
    # ==================== 數據庫配置 ====================
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'sqlite:///cat_care.db'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
    }
    
    # ==================== JWT 配置 (暫未啟用) ====================
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=30)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=90)
    
    # ==================== Celery 配置 ====================
    CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0')
    CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
    CELERY_TASK_SERIALIZER = 'json'
    CELERY_RESULT_SERIALIZER = 'json'
    CELERY_ACCEPT_CONTENT = ['json']
    
    # ==================== 日誌配置 ====================
    LOG_LEVEL = 'INFO'
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # ==================== Flask JSON 配置 ====================
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = True
    JSON_AS_ASCII = False
    
    # ==================== 評語配置 ====================
    COMMENTARY_CONFIG = {
        'ENABLED': True,
        'GENERATION_TIME': '21:00',              # 生成時間 (21:00 = 晚上 9 點)
        'TIMEZONE': 'Asia/Taipei',
        'CHANNELS': ['in_app', 'sms'],          # 發送渠道
        'SMS_CHARACTER_LIMIT': 160,              # 短信字數限制
        'RETENTION_DAYS': 365,                  # 評語保留天數
        'MAX_RETRIES': 3,                       # 最大重試次數
    }
    
    # ==================== 短信配置 ====================
    SMS_CONFIG = {
        'PROVIDER': 'mock',                     # 'aliyun', 'tencent', 'mock'
        'MOCK_MODE': True,                      # 是否使用模擬模式
        'API_KEY': os.getenv('SMS_API_KEY', ''),
        'API_SECRET': os.getenv('SMS_API_SECRET', ''),
        'SIGN_NAME': '貓咪照顧系統',
    }
    
    # ==================== 應用限制 ====================
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024      # 最大上傳文件 16MB
    JSON_BODY_MAX_SIZE = 1024 * 1024           # 最大 JSON 體積 1MB
    
    # ==================== 分頁配置 ====================
    DEFAULT_PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100
    
    # ==================== 緩存配置 ====================
    CACHE_TYPE = 'simple'
    CACHE_DEFAULT_TIMEOUT = 300


class DevelopmentConfig(Config):
    """
    開發配置
    """
    DEBUG = True
    SQLALCHEMY_ECHO = True
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'sqlite:///cat_care_dev.db'
    )
    
    # 開發環境使用簡單的內存緩存
    CACHE_TYPE = 'simple'


class TestingConfig(Config):
    """
    測試配置
    """
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    
    # 測試環境禁用 CSRF 保護
    WTF_CSRF_ENABLED = False
    
    # 使用簡單緩存
    CACHE_TYPE = 'simple'


class StagingConfig(Config):
    """
    預發布配置
    """
    DEBUG = False
    SQLALCHEMY_ECHO = False
    
    # 預發布環境連接生產數據庫
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'postgresql://user:password@localhost/cat_care_staging'
    )


class ProductionConfig(Config):
    """
    生產配置
    """
    DEBUG = False
    TESTING = False
    SQLALCHEMY_ECHO = False
    
    # 生產環境連接 PostgreSQL
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'postgresql://user:password@localhost/cat_care_production'
    )
    
    # 生產環境使用 Redis 緩存
    CACHE_TYPE = 'redis'
    CACHE_REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/1')
    
    # 使用環境變量中的密鑰
    SECRET_KEY = os.getenv('SECRET_KEY', 'prod-secret-key-change-me')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'prod-jwt-secret-key-change-me')
    
    @classmethod
    def validate(cls):
        """驗證生產環境配置"""
        if not os.getenv('SECRET_KEY') or not os.getenv('JWT_SECRET_KEY'):
            raise ValueError('生產環境必須設置 SECRET_KEY 和 JWT_SECRET_KEY')


# ==================== 配置字典 ====================

config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'staging': StagingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}


# ==================== 配置驗證 ====================

def get_config(config_name=None):
    """
    獲取配置對象
    
    參數:
        config_name: 配置名稱
    
    返回:
        配置對象
    """
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    return config.get(config_name, config['default'])

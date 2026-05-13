# 貓咪照顧管理系統 - 應用入口
# 文件位置: backend/run.py

import os
from dotenv import load_dotenv

# 加載環境變量
load_dotenv()

from app import create_app


if __name__ == '__main__':
    # 獲取環境變量
    env = os.getenv('FLASK_ENV', 'development')
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', '5000'))
    
    # 創建應用
    app = create_app(env)
    
    # 啟動應用
    app.run(
        host=host,
        port=port,
        debug=debug,
        use_reloader=debug
    )

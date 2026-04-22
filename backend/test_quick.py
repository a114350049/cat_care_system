# 貓咪照顧管理系統 - 快速測試腳本
# 文件位置: backend/test_quick.py

"""
快速測試腳本 - 驗證後端是否正常工作

運行方法:
    cd backend
    python test_quick.py
"""

import os
import sys
from app import create_app, db
from models import User, Cat, FeedingRecord, HealthAssessment, DailyCommentary
from services.auth_service import AuthService
from services.health_calculator import HealthCalculator
from services.commentary_service import CommentaryService
from datetime import datetime, date, timedelta


def print_section(title):
    """打印分隔符"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def test_database():
    """測試數據庫初始化"""
    print_section("1. 測試數據庫初始化")
    
    try:
        db.create_all()
        print("✅ 數據庫初始化成功")
        return True
    except Exception as e:
        print(f"❌ 數據庫初始化失敗: {str(e)}")
        return False


def test_user_registration():
    """測試用戶註冊"""
    print_section("2. 測試用戶註冊")
    
    try:
        # 清空測試數據
        User.query.delete()
        db.session.commit()
        
        success, message, user_data = AuthService.register(
            username="testuser",
            email="test@example.com",
            password="password123",
            phone="1234567890"
        )
        
        if success and user_data:
            print(f"✅ 用戶註冊成功")
            print(f"   用戶 ID: {user_data['id']}")
            print(f"   用戶名: {user_data['username']}")
            print(f"   郵箱: {user_data['email']}")
            return True, user_data['id']
        else:
            print(f"❌ 用戶註冊失敗: {message}")
            return False, None
    
    except Exception as e:
        print(f"❌ 用戶註冊測試異常: {str(e)}")
        return False, None


def test_user_login(username="testuser", password="password123"):
    """測試用戶登錄"""
    print_section("3. 測試用戶登錄")
    
    try:
        success, message, token, user_data = AuthService.login(username, password)
        
        if success and token:
            print(f"✅ 用戶登錄成功")
            print(f"   Token: {token[:20]}...")
            print(f"   用戶: {user_data['username']}")
            return True, token
        else:
            print(f"❌ 用戶登錄失敗: {message}")
            return False, None
    
    except Exception as e:
        print(f"❌ 用戶登錄測試異常: {str(e)}")
        return False, None


def test_cat_creation(user_id):
    """測試貓咪創建"""
    print_section("4. 測試貓咪創建")
    
    try:
        cat = Cat(
            user_id=user_id,
            name="小花",
            breed="波斯貓",
            weight=4.5,
            gender="F",
            color="白色"
        )
        
        db.session.add(cat)
        db.session.commit()
        
        print(f"✅ 貓咪創建成功")
        print(f"   貓咪 ID: {cat.id}")
        print(f"   貓咪名字: {cat.name}")
        print(f"   品種: {cat.breed}")
        return True, cat.id
    
    except Exception as e:
        db.session.rollback()
        print(f"❌ 貓咪創建失敗: {str(e)}")
        return False, None


def test_feeding_record(cat_id):
    """測試進食記錄"""
    print_section("5. 測試進食記錄")
    
    try:
        today = date.today()
        
        # 創建多條進食記錄
        for i in range(3):
            record = FeedingRecord(
                cat_id=cat_id,
                feeding_date=today,
                feeding_time=datetime.strptime(f"0{i+1}:00:00", '%H:%M:%S').time(),
                food_type="dry",
                amount_grams=50 + i * 10,
                food_brand="測試品牌"
            )
            db.session.add(record)
        
        db.session.commit()
        
        count = FeedingRecord.query.filter_by(cat_id=cat_id, feeding_date=today).count()
        
        print(f"✅ 進食記錄創建成功")
        print(f"   今日進食記錄數: {count}")
        return True
    
    except Exception as e:
        db.session.rollback()
        print(f"❌ 進食記錄創建失敗: {str(e)}")
        return False


def test_health_calculation(cat_id):
    """測試健康計算"""
    print_section("6. 測試健康計算")
    
    try:
        today = date.today()
        
        # 計算健康指標
        metrics = HealthCalculator.calculate_health_metrics(cat_id, today)
        print(f"✅ 健康指標計算成功")
        print(f"   每日進食量: {metrics.daily_intake_grams} 克")
        print(f"   進食頻率: {metrics.feeding_frequency} 次")
        print(f"   規律評分: {metrics.regularity_score}")
        
        # 計算健康評估
        assessment = HealthCalculator.calculate_health_assessment(cat_id, today)
        print(f"✅ 健康評估計算成功")
        print(f"   身體評分: {assessment.physical_score}/100")
        print(f"   心理評分: {assessment.psychological_score}/100")
        print(f"   綜合評分: {assessment.overall_health_score}/100")
        print(f"   風險等級: {assessment.risk_level}")
        
        return True
    
    except Exception as e:
        print(f"❌ 健康計算失敗: {str(e)}")
        return False


def test_commentary_generation(user_id, cat_id):
    """測試評語生成"""
    print_section("7. 測試評語生成")
    
    try:
        today = date.today()
        
        success, message, commentary_data = CommentaryService.generate_daily_commentary(
            cat_id,
            user_id,
            today
        )
        
        if success and commentary_data:
            print(f"✅ 評語生成成功")
            print(f"   身體狀況: {commentary_data['physical_summary']}")
            print(f"   心理狀況: {commentary_data['psychological_summary']}")
            print(f"   進食評語: {commentary_data['feeding_comment']}")
            print(f"   建議: {commentary_data['suggestion']}")
            return True
        else:
            print(f"❌ 評語生成失敗: {message}")
            return False
    
    except Exception as e:
        print(f"❌ 評語生成測試異常: {str(e)}")
        return False


def main():
    """主測試函數"""
    print("\n" + "="*60)
    print("  貓咪照顧管理系統 - 後端快速測試")
    print("="*60)
    
    # 創建應用上下文
    app = create_app('testing')
    
    with app.app_context():
        # 1. 測試數據庫
        if not test_database():
            return
        
        # 2. 測試用戶註冊
        success, user_id = test_user_registration()
        if not success:
            return
        
        # 3. 測試用戶登錄
        success, token = test_user_login()
        if not success:
            return
        
        # 4. 測試貓咪創建
        success, cat_id = test_cat_creation(user_id)
        if not success:
            return
        
        # 5. 測試進食記錄
        if not test_feeding_record(cat_id):
            return
        
        # 6. 測試健康計算
        if not test_health_calculation(cat_id):
            return
        
        # 7. 測試評語生成
        if not test_commentary_generation(user_id, cat_id):
            return
        
        # 完成
        print_section("✅ 所有測試完成")
        print("後端系統正常工作！")
        print("\n" + "="*60 + "\n")


if __name__ == '__main__':
    main()

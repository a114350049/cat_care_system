# 貓咪照顧管理系統 - 日末評語功能實現框架
# 文件位置: backend/services/commentary_service.py

"""
日末評語生成和發送服務

主要功能:
1. 定時生成日評語
2. 發送應用內通知
3. 發送短信通知
4. 評語內容生成
5. 評語管理
"""

from datetime import datetime, date
from typing import Optional, List, Dict
import random
from enum import Enum

# ============== 評語內容模板 ==============

class ScoreLevel(Enum):
    """評分等級"""
    EXCELLENT = (80, 100, 'excellent')      # 優秀
    GOOD = (60, 79, 'good')                 # 良好
    FAIR = (40, 59, 'fair')                 # 一般
    POOR = (0, 39, 'poor')                  # 較差


class CommentaryTemplate:
    """評語內容模板庫"""
    
    # 身體狀況評語
    PHYSICAL_SUMMARIES = {
        'excellent': [
            "小{name}今天胃口真好呢！進食量穩穩的，身體棒棒的！",
            "{name}今天吃得可香了，營養進補得很到位呢！",
            "咪咪今天進食很主動，身體狀況妥妥的沒問題！",
        ],
        'good': [
            "小{name}今天進食正常，身體狀況保持得很好呢~",
            "{name}今天的飲食很規律，健康指數不錯喔！",
            "咪咪今天吃得均勻，身體素質保持得不錯呢！",
        ],
        'fair': [
            "小{name}今天進食量有點少，要多注意營養喔~",
            "{name}進食不太穩定，可以試試調整下食物種類呢！",
            "咪咪今天食量比平時少了一些，要觀察一下呢！",
        ],
        'poor': [
            "⚠️ 小{name}今天進食異常，建議觀察後考慮看醫生喔",
            "⚠️ {name}今天食慾下降，要引起重視呢！",
            "⚠️ 咪咪今天進食情況不理想，需要多關注喔！",
        ]
    }
    
    # 心理狀況評語
    PSYCHOLOGICAL_SUMMARIES = {
        'excellent': [
            "小{name}今天進食很規律，看起來心情賊好！",
            "咪咪按時吃飯，一副開開心心的樣子呢~",
            "{name}今天進食時間穩定，心理狀態超級棒呢！",
        ],
        'good': [
            "小{name}今天狀態穩定，心情看起來也不錯喔！",
            "咪咪保持著規律的進食習慣，狀態很穩定呢！",
            "{name}今天進食安定，心理狀態保持得很好呢~",
        ],
        'fair': [
            "小{name}今天進食時間有點亂，可能是有點焦慮呢...",
            "咪咪今天的進食規律不太穩定，可能需要陪伴喔！",
            "{name}進食規律有波動，可能心情有點不穩定呢~",
        ],
        'poor': [
            "⚠️ 小{name}今天進食很不規律，可能心理有點不安呢...",
            "⚠️ 咪咪今天食慾很不穩定，要好好陪伴他喔！",
            "⚠️ {name}今天進食混亂，可能承受了一些壓力呢...",
        ]
    }
    
    # 進食規律評語
    FEEDING_COMMENTS = {
        'excellent': [
            "今天一共進食了{frequency}次，每次都吃得香香的呢~",
            "{name}今天進食次數規律({frequency}次)，時間也穩定得很好！",
        ],
        'good': [
            "今天進食了{frequency}次，進食規律性保持得不錯呢~",
            "{name}今天進食次數還不錯({frequency}次)，習慣很穩定！",
        ],
        'fair': [
            "今天進食了{frequency}次，但進食時間有些波動呢~",
        ],
        'poor': [
            "⚠️ 今天進食只有{frequency}次，進食規律很混亂呢...",
        ]
    }
    
    # 建議
    SUGGESTIONS = {
        'excellent': [
            "繼續保持規律飲食，{name}的身心健康都棒棒的！",
            "太棒了！{name}今天表現完美，就這樣保持～",
        ],
        'good': [
            "不錯呢！保持這樣的進食習慣，{name}會更健康的！",
        ],
        'fair': [
            "試試調整下進食時間或食物種類，多陪伴{name}呢~",
            "建議多觀察{name}的狀態，可能需要更多關注和陪伴呢~",
        ],
        'poor': [
            "⚠️ 建議馬上調整飲食方案，必要時請咨詢獸醫喔！",
            "⚠️ {name}今天狀況不太好，請務必密切觀察呢！",
        ]
    }


# ============== 評語生成服務 ==============

class DailyCommentaryService:
    """日末評語生成和發送服務"""
    
    def get_score_level(self, score: int) -> ScoreLevel:
        """根據評分獲取等級"""
        for level in ScoreLevel:
            if level.value[0] <= score <= level.value[1]:
                return level
        return ScoreLevel.POOR
    
    def generate_physical_summary(self, cat_name: str, physical_score: int) -> str:
        """生成身體狀況評語"""
        level = self.get_score_level(physical_score)
        templates = CommentaryTemplate.PHYSICAL_SUMMARIES[level.value[2]]
        template = random.choice(templates)
        return template.format(name=cat_name)
    
    def generate_psychological_summary(self, cat_name: str, 
                                       psychological_score: int) -> str:
        """生成心理狀況評語"""
        level = self.get_score_level(psychological_score)
        templates = CommentaryTemplate.PSYCHOLOGICAL_SUMMARIES[level.value[2]]
        template = random.choice(templates)
        return template.format(name=cat_name)
    
    def generate_feeding_comment(self, cat_name: str, feeding_frequency: int,
                                 regularity_score: float) -> str:
        """生成進食規律評語"""
        if regularity_score >= 80:
            level_key = 'excellent'
        elif regularity_score >= 60:
            level_key = 'good'
        elif regularity_score >= 40:
            level_key = 'fair'
        else:
            level_key = 'poor'
        
        templates = CommentaryTemplate.FEEDING_COMMENTS[level_key]
        template = random.choice(templates)
        return template.format(name=cat_name, frequency=feeding_frequency)
    
    def generate_suggestion(self, cat_name: str, physical_score: int,
                           psychological_score: int) -> str:
        """生成改善建議"""
        avg_score = (physical_score + psychological_score) / 2
        level = self.get_score_level(int(avg_score))
        templates = CommentaryTemplate.SUGGESTIONS[level.value[2]]
        template = random.choice(templates)
        return template.format(name=cat_name)
    
    def compose_full_commentary(self, cat_name: str,
                                physical_summary: str, 
                                psychological_summary: str,
                                feeding_comment: str,
                                suggestion: str,
                                physical_score: int,
                                psychological_score: int) -> str:
        """組合完整評語"""
        today = date.today().strftime('%Y-%m-%d')
        
        commentary = f"""🌟 {cat_name} 的今日健康評語 🐱
📅 日期：{today}

💪 身體狀況
{physical_summary}

😊 心理狀況
{psychological_summary}

🍽️  進食規律
{feeding_comment}

💡 今日建議
{suggestion}

📊 評分：身體 {physical_score}/100 | 心理 {psychological_score}/100"""
        
        return commentary
    
    def generate_sms_text(self, cat_name: str) -> str:
        """生成短信文本（限制在 160 字以內）"""
        sms_text = f"[貓咪照顧] {cat_name}今日健康評語 🐱 查看應用了解詳細信息"
        if len(sms_text) > 160:
            sms_text = sms_text[:157] + "..."
        return sms_text
    
    def generate_commentary(self, cat_data: Dict) -> Dict:
        """生成日評語"""
        cat_name = cat_data.get('cat_name', '貓咪')
        physical_score = cat_data.get('physical_score', 50)
        psychological_score = cat_data.get('psychological_score', 50)
        feeding_frequency = cat_data.get('feeding_frequency', 0)
        regularity_score = cat_data.get('regularity_score', 50)
        
        # 生成各部分評語
        physical_summary = self.generate_physical_summary(cat_name, physical_score)
        psychological_summary = self.generate_psychological_summary(cat_name, psychological_score)
        feeding_comment = self.generate_feeding_comment(cat_name, feeding_frequency, regularity_score)
        suggestion = self.generate_suggestion(cat_name, physical_score, psychological_score)
        
        # 組合完整評語
        full_commentary = self.compose_full_commentary(
            cat_name=cat_name,
            physical_summary=physical_summary,
            psychological_summary=psychological_summary,
            feeding_comment=feeding_comment,
            suggestion=suggestion,
            physical_score=physical_score,
            psychological_score=psychological_score
        )
        
        # 生成短信文本
        sms_text = self.generate_sms_text(cat_name)
        
        return {
            'cat_id': cat_data.get('cat_id'),
            'physical_summary': physical_summary,
            'psychological_summary': psychological_summary,
            'feeding_comment': feeding_comment,
            'suggestion': suggestion,
            'full_commentary': full_commentary,
            'sms_text': sms_text
        }


# ============== 測試示例 ==============

if __name__ == '__main__':
    service = DailyCommentaryService()
    
    # 測試數據
    cat_data = {
        'cat_id': 1,
        'cat_name': '小花',
        'physical_score': 85,
        'psychological_score': 80,
        'feeding_frequency': 3,
        'regularity_score': 90
    }
    
    # 生成評語
    commentary = service.generate_commentary(cat_data)
    
    print("=" * 50)
    print("完整評語:")
    print("=" * 50)
    print(commentary['full_commentary'])
    print("\n" + "=" * 50)
    print("短信:")
    print("=" * 50)
    print(commentary['sms_text'])

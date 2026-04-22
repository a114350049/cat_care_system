# 貓咪照顧管理系統 - 健康計算引擎
# 文件位置: backend/services/health_calculator.py

from models.feeding_record import FeedingRecord
from models.health_metrics import HealthMetrics
from models.health_assessment import HealthAssessment
from app import db
from datetime import datetime, date, timedelta
import statistics


class HealthCalculator:
    """健康計算引擎"""
    
    # 正常進食量範圍 (克)
    NORMAL_DAILY_INTAKE_MIN = 30
    NORMAL_DAILY_INTAKE_MAX = 200
    
    # 正常進食頻率
    NORMAL_FEEDING_FREQUENCY_MIN = 1
    NORMAL_FEEDING_FREQUENCY_MAX = 4
    
    @staticmethod
    def calculate_health_metrics(cat_id, date_obj):
        """
        計算特定日期的健康指標
        
        返回:
            HealthMetrics 對象
        """
        # 獲取該日期的進食記錄
        records = FeedingRecord.query.filter_by(
            cat_id=cat_id,
            feeding_date=date_obj
        ).all()
        
        # 計算每日進食量
        daily_intake = sum(r.amount_grams for r in records)
        
        # 計算進食頻率
        feeding_frequency = len(records)
        
        # 計算進食規律評分
        regularity_score = HealthCalculator._calculate_regularity_score(
            cat_id, 
            date_obj, 
            feeding_frequency
        )
        
        # 計算進食量變化
        intake_variation = HealthCalculator._calculate_intake_variation(
            cat_id, 
            date_obj, 
            daily_intake
        )
        
        # 查詢或創建 HealthMetrics
        metrics = HealthMetrics.query.filter_by(
            cat_id=cat_id,
            date=date_obj
        ).first()
        
        if not metrics:
            metrics = HealthMetrics(cat_id=cat_id, date=date_obj)
        
        # 更新指標
        metrics.daily_intake_grams = daily_intake if daily_intake > 0 else None
        metrics.feeding_frequency = feeding_frequency if feeding_frequency > 0 else None
        metrics.regularity_score = regularity_score
        metrics.intake_variation = intake_variation
        
        db.session.add(metrics)
        db.session.commit()
        
        return metrics
    
    @staticmethod
    def _calculate_regularity_score(cat_id, date_obj, feeding_frequency):
        """
        計算進食規律評分 (0-100)
        
        基於:
        - 進食次數是否在正常範圍
        - 過去 7 天的進食規律性
        """
        score = 50  # 基礎分數
        
        # 檢查進食頻率
        if HealthCalculator.NORMAL_FEEDING_FREQUENCY_MIN <= feeding_frequency <= HealthCalculator.NORMAL_FEEDING_FREQUENCY_MAX:
            score += 25
        elif feeding_frequency == 0:
            score -= 50
        else:
            score -= 10
        
        # 檢查過去 7 天的規律性
        seven_days_ago = date_obj - timedelta(days=6)
        records_7days = FeedingRecord.query.filter(
            FeedingRecord.cat_id == cat_id,
            FeedingRecord.feeding_date >= seven_days_ago,
            FeedingRecord.feeding_date <= date_obj
        ).all()
        
        if records_7days:
            # 計算每天的進食次數
            daily_frequencies = {}
            for record in records_7days:
                key = record.feeding_date
                daily_frequencies[key] = daily_frequencies.get(key, 0) + 1
            
            # 計算規律性（變異係數）
            if len(daily_frequencies) > 1:
                frequencies = list(daily_frequencies.values())
                mean = statistics.mean(frequencies)
                if mean > 0:
                    std_dev = statistics.stdev(frequencies)
                    cv = std_dev / mean  # 變異係數
                    
                    # 根據變異係數調整分數
                    if cv < 0.2:  # 很規律
                        score += 25
                    elif cv < 0.5:  # 比較規律
                        score += 10
        
        return max(0, min(100, score))
    
    @staticmethod
    def _calculate_intake_variation(cat_id, date_obj, current_intake):
        """
        計算進食量變化率 (%)
        
        基於過去 7 天的平均進食量
        """
        seven_days_ago = date_obj - timedelta(days=6)
        records_7days = FeedingRecord.query.filter(
            FeedingRecord.cat_id == cat_id,
            FeedingRecord.feeding_date >= seven_days_ago,
            FeedingRecord.feeding_date < date_obj  # 不包括今天
        ).all()
        
        if not records_7days:
            return 0
        
        # 計算每日進食量
        daily_intakes = {}
        for record in records_7days:
            key = record.feeding_date
            daily_intakes[key] = daily_intakes.get(key, 0) + record.amount_grams
        
        avg_intake = sum(daily_intakes.values()) / len(daily_intakes)
        
        if avg_intake == 0:
            return 0
        
        # 計算變化率
        variation = abs(current_intake - avg_intake) / avg_intake * 100
        
        return round(variation, 2)
    
    @staticmethod
    def calculate_health_assessment(cat_id, date_obj):
        """
        計算健康評估
        
        返回:
            HealthAssessment 對象
        """
        # 獲取今日指標
        metrics = HealthMetrics.query.filter_by(
            cat_id=cat_id,
            date=date_obj
        ).first()
        
        if not metrics:
            metrics = HealthCalculator.calculate_health_metrics(cat_id, date_obj)
        
        # 計算身體健康評分
        physical_score = HealthCalculator._calculate_physical_score(metrics)
        
        # 計算心理健康評分
        psychological_score = HealthCalculator._calculate_psychological_score(metrics, cat_id, date_obj)
        
        # 計算綜合健康評分
        overall_score = (physical_score + psychological_score) // 2
        
        # 獲取風險等級
        risk_level = HealthAssessment.get_risk_level(overall_score)
        
        # 生成風險因素和建議
        risk_factors, recommendations = HealthCalculator._generate_recommendations(
            metrics, 
            physical_score, 
            psychological_score
        )
        
        # 查詢或創建評估記錄
        assessment = HealthAssessment.query.filter_by(
            cat_id=cat_id,
            assessment_date=date_obj
        ).first()
        
        if not assessment:
            assessment = HealthAssessment(cat_id=cat_id, assessment_date=date_obj)
        
        # 更新評估
        assessment.physical_score = physical_score
        assessment.psychological_score = psychological_score
        assessment.overall_health_score = overall_score
        assessment.risk_level = risk_level
        assessment.risk_factors = risk_factors
        assessment.recommendations = recommendations
        
        db.session.add(assessment)
        db.session.commit()
        
        return assessment
    
    @staticmethod
    def _calculate_physical_score(metrics):
        """
        計算身體健康評分 (0-100)
        
        基於進食量是否在正常範圍
        """
        if not metrics or not metrics.daily_intake_grams:
            return 50
        
        intake = metrics.daily_intake_grams
        
        if HealthCalculator.NORMAL_DAILY_INTAKE_MIN <= intake <= HealthCalculator.NORMAL_DAILY_INTAKE_MAX:
            return 80
        elif (HealthCalculator.NORMAL_DAILY_INTAKE_MIN * 0.7) <= intake <= (HealthCalculator.NORMAL_DAILY_INTAKE_MAX * 1.3):
            return 60
        elif intake == 0:
            return 20
        else:
            return 40
    
    @staticmethod
    def _calculate_psychological_score(metrics, cat_id, date_obj):
        """
        計算心理健康評分 (0-100)
        
        基於進食規律性
        """
        if not metrics:
            return 50
        
        # 使用規律性評分作為基礎
        score = min(100, metrics.regularity_score * 0.8 + 20)
        
        return int(score)
    
    @staticmethod
    def _generate_recommendations(metrics, physical_score, psychological_score):
        """生成風險因素和改善建議"""
        risk_factors = []
        recommendations = []
        
        if not metrics or not metrics.daily_intake_grams:
            risk_factors.append('缺少進食數據')
            recommendations.append('請記錄貓咪的進食情況')
        
        elif metrics.daily_intake_grams < HealthCalculator.NORMAL_DAILY_INTAKE_MIN:
            risk_factors.append('進食量不足')
            recommendations.append('增加進食量或更換食物種類')
        
        elif metrics.daily_intake_grams > HealthCalculator.NORMAL_DAILY_INTAKE_MAX:
            risk_factors.append('進食過多')
            recommendations.append('減少進食量以防止肥胖')
        
        if metrics.regularity_score < 50:
            risk_factors.append('進食不規律')
            recommendations.append('建立定時進食習慣')
        
        if metrics.intake_variation > 50:
            risk_factors.append('進食量波動大')
            recommendations.append('保持穩定的進食量和時間')
        
        if not risk_factors:
            recommendations.append('保持現有飲食習慣，定期監測健康狀況')
        
        return ' | '.join(risk_factors) if risk_factors else '無', ' | '.join(recommendations)
    
    @staticmethod
    def get_health_trend(cat_id, days=7):
        """
        獲取健康趨勢 (最近 N 天)
        
        返回:
            list of HealthAssessment
        """
        start_date = date.today() - timedelta(days=days-1)
        end_date = date.today()
        
        assessments = HealthAssessment.query.filter(
            HealthAssessment.cat_id == cat_id,
            HealthAssessment.assessment_date >= start_date,
            HealthAssessment.assessment_date <= end_date
        ).order_by(HealthAssessment.assessment_date.asc()).all()
        
        return assessments

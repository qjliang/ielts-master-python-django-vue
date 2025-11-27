"""Progress serializers"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from apps.progress.models import DailyPlan, LearningSession, StudyStatistics

User = get_user_model()


class DailyPlanSerializer(serializers.ModelSerializer):
    """每日计划序列化器"""

    phase_display = serializers.CharField(source='get_phase_display', read_only=True)
    progress_summary = serializers.SerializerMethodField()

    class Meta:
        model = DailyPlan
        fields = [
            'id', 'user', 'date', 'vocabulary_goal', 'reading_goal',
            'writing_goal', 'speaking_goal', 'listening_goal',
            'sessions', 'total_time', 'phase', 'phase_display',
            'motivation', 'is_completed', 'completion_percentage',
            'progress_summary', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']

    def get_progress_summary(self, obj):
        """获取进度摘要"""
        total_goals = (
            obj.vocabulary_goal + obj.reading_goal + obj.writing_goal +
            obj.speaking_goal + obj.listening_goal
        )

        return {
            'total_goals': total_goals,
            'completion_percentage': obj.completion_percentage,
            'is_completed': obj.is_completed
        }


class LearningSessionSerializer(serializers.ModelSerializer):
    """学习会话序列化器"""

    type_display = serializers.CharField(source='get_session_type_display', read_only=True)
    duration_minutes = serializers.SerializerMethodField()

    class Meta:
        model = LearningSession
        fields = [
            'id', 'user', 'session_type', 'type_display',
            'start_time', 'end_time', 'duration', 'duration_minutes',
            'xp_earned', 'coins_earned', 'items_completed',
            'details', 'notes'
        ]
        read_only_fields = ['id', 'user']

    def get_duration_minutes(self, obj):
        """将秒转换为分钟"""
        return round(obj.duration / 60, 1) if obj.duration else 0


class StudyStatisticsSerializer(serializers.ModelSerializer):
    """学习统计序列化器"""

    period_display = serializers.CharField(source='get_period_type_display', read_only=True)
    average_session_time = serializers.SerializerMethodField()

    class Meta:
        model = StudyStatistics
        fields = [
            'id', 'user', 'period_type', 'period_display', 'period',
            'total_study_time', 'total_sessions', 'active_days',
            'average_session_time', 'vocabulary_count', 'reading_count',
            'writing_count', 'speaking_count', 'listening_count',
            'avg_reading_score', 'avg_writing_score',
            'avg_speaking_score', 'avg_listening_score',
            'xp_earned', 'coins_earned', 'achievements_unlocked',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']

    def get_average_session_time(self, obj):
        """计算平均会话时间"""
        if obj.total_sessions > 0:
            return round(obj.total_study_time / obj.total_sessions, 1)
        return 0

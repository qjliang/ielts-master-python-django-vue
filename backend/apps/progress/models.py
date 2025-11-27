"""Progress models"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class DailyPlan(models.Model):
    """每日学习计划模型"""

    PHASE_CHOICES = [
        ('morning', 'Morning'),
        ('afternoon', 'Afternoon'),
        ('evening', 'Evening'),
        ('flexible', 'Flexible'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='daily_plans',
        verbose_name='用户'
    )
    date = models.DateField(verbose_name='日期')

    # 学习目标
    vocabulary_goal = models.IntegerField(default=20, verbose_name='词汇目标数')
    reading_goal = models.IntegerField(default=1, verbose_name='阅读目标数')
    writing_goal = models.IntegerField(default=1, verbose_name='写作目标数')
    speaking_goal = models.IntegerField(default=1, verbose_name='口语目标数')
    listening_goal = models.IntegerField(default=1, verbose_name='听力目标数')

    # 计划详情
    sessions = models.JSONField(default=list, blank=True, verbose_name='学习会话')
    total_time = models.IntegerField(default=0, verbose_name='总学习时间(分钟)')
    phase = models.CharField(max_length=20, choices=PHASE_CHOICES, default='flexible', verbose_name='学习时段')
    motivation = models.TextField(blank=True, verbose_name='学习动机')

    # 完成状态
    is_completed = models.BooleanField(default=False, verbose_name='是否完成')
    completion_percentage = models.IntegerField(default=0, verbose_name='完成百分比')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'daily_plans'
        verbose_name = '每日计划'
        verbose_name_plural = '每日计划'
        unique_together = [['user', 'date']]
        ordering = ['-date']

    def __str__(self):
        return f"{self.user.username} - {self.date}"


class LearningSession(models.Model):
    """学习会话记录模型"""

    SESSION_TYPE_CHOICES = [
        ('vocabulary', 'Vocabulary'),
        ('reading', 'Reading'),
        ('writing', 'Writing'),
        ('speaking', 'Speaking'),
        ('listening', 'Listening'),
        ('practice', 'Practice Test'),
        ('review', 'Review'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='learning_sessions',
        verbose_name='用户'
    )
    session_type = models.CharField(max_length=20, choices=SESSION_TYPE_CHOICES, verbose_name='会话类型')
    start_time = models.DateTimeField(verbose_name='开始时间')
    end_time = models.DateTimeField(null=True, blank=True, verbose_name='结束时间')
    duration = models.IntegerField(default=0, verbose_name='时长(秒)')

    # 学习成果
    xp_earned = models.IntegerField(default=0, verbose_name='获得经验')
    coins_earned = models.IntegerField(default=0, verbose_name='获得金币')
    items_completed = models.IntegerField(default=0, verbose_name='完成项目数')

    # 详细数据
    details = models.JSONField(default=dict, blank=True, verbose_name='详细信息')
    notes = models.TextField(blank=True, verbose_name='备注')

    class Meta:
        db_table = 'learning_sessions'
        verbose_name = '学习会话记录'
        verbose_name_plural = '学习会话记录'
        ordering = ['-start_time']
        indexes = [
            models.Index(fields=['user', '-start_time']),
            models.Index(fields=['session_type']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.get_session_type_display()} ({self.duration}s)"


class StudyStatistics(models.Model):
    """学习统计模型（每周/每月汇总）"""

    PERIOD_TYPE_CHOICES = [
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='study_statistics',
        verbose_name='用户'
    )
    period_type = models.CharField(max_length=20, choices=PERIOD_TYPE_CHOICES, verbose_name='周期类型')
    period = models.CharField(max_length=20, verbose_name='周期')  # '2024-W01' or '2024-01'

    # 时间统计
    total_study_time = models.IntegerField(default=0, verbose_name='总学习时间(分钟)')
    total_sessions = models.IntegerField(default=0, verbose_name='总会话数')
    active_days = models.IntegerField(default=0, verbose_name='活跃天数')

    # 各模块统计
    vocabulary_count = models.IntegerField(default=0, verbose_name='词汇学习数')
    reading_count = models.IntegerField(default=0, verbose_name='阅读练习数')
    writing_count = models.IntegerField(default=0, verbose_name='写作练习数')
    speaking_count = models.IntegerField(default=0, verbose_name='口语练习数')
    listening_count = models.IntegerField(default=0, verbose_name='听力练习数')

    # 分数统计
    avg_reading_score = models.FloatField(null=True, blank=True, verbose_name='平均阅读分数')
    avg_writing_score = models.FloatField(null=True, blank=True, verbose_name='平均写作分数')
    avg_speaking_score = models.FloatField(null=True, blank=True, verbose_name='平均口语分数')
    avg_listening_score = models.FloatField(null=True, blank=True, verbose_name='平均听力分数')

    # 成就统计
    xp_earned = models.IntegerField(default=0, verbose_name='获得经验')
    coins_earned = models.IntegerField(default=0, verbose_name='获得金币')
    achievements_unlocked = models.IntegerField(default=0, verbose_name='解锁成就数')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'study_statistics'
        verbose_name = '学习统计'
        verbose_name_plural = '学习统计'
        unique_together = [['user', 'period_type', 'period']]
        ordering = ['-period']

    def __str__(self):
        return f"{self.user.username} - {self.period_type} {self.period}"

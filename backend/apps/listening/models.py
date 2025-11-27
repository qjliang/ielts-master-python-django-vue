"""Listening models"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class ListeningMaterial(models.Model):
    """听力材料模型"""

    TYPE_CHOICES = [
        ('conversation', 'Conversation'),
        ('lecture', 'Lecture'),
        ('news', 'News'),
        ('interview', 'Interview'),
        ('monologue', 'Monologue'),
    ]

    ACCENT_CHOICES = [
        ('british', 'British'),
        ('american', 'American'),
        ('australian', 'Australian'),
        ('canadian', 'Canadian'),
        ('mixed', 'Mixed'),
    ]

    DIFFICULTY_CHOICES = [
        (1, 'Easy'),
        (2, 'Medium'),
        (3, 'Hard'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255, verbose_name='标题')
    type = models.CharField(max_length=50, choices=TYPE_CHOICES, blank=True, verbose_name='类型')
    level = models.IntegerField(choices=DIFFICULTY_CHOICES, default=1, verbose_name='难度等级')
    duration = models.IntegerField(verbose_name='时长(秒)')
    accent = models.CharField(max_length=50, choices=ACCENT_CHOICES, blank=True, verbose_name='口音')
    topics = models.JSONField(default=list, blank=True, verbose_name='话题标签')
    audio_url = models.CharField(max_length=500, verbose_name='音频URL')
    transcript = models.TextField(blank=True, verbose_name='听力原文')
    questions = models.JSONField(default=list, verbose_name='问题列表')
    answers = models.JSONField(default=list, verbose_name='正确答案')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'listening_materials'
        verbose_name = '听力材料'
        verbose_name_plural = '听力材料'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_type_display()})"


class ListeningPractice(models.Model):
    """听力练习记录模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='listening_practices',
        verbose_name='用户'
    )
    material = models.ForeignKey(
        ListeningMaterial,
        on_delete=models.CASCADE,
        related_name='practices',
        verbose_name='材料'
    )
    score = models.FloatField(verbose_name='分数(0-9)')
    correct_answers = models.IntegerField(verbose_name='正确答案数')
    total_questions = models.IntegerField(verbose_name='总题数')
    duration = models.IntegerField(verbose_name='用时(秒)')
    user_answers = models.JSONField(default=dict, verbose_name='用户答案')
    feedback = models.JSONField(default=dict, blank=True, verbose_name='详细反馈')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='完成时间')

    class Meta:
        db_table = 'listening_practice'
        verbose_name = '听力练习记录'
        verbose_name_plural = '听力练习记录'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.material.title} ({self.score})"

    @property
    def accuracy(self):
        """计算准确率"""
        if self.total_questions == 0:
            return 0
        return (self.correct_answers / self.total_questions) * 100

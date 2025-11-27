"""Speaking models"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class SpeakingTopic(models.Model):
    """口语话题模型"""

    PART_CHOICES = [
        (1, 'Part 1 - Introduction'),
        (2, 'Part 2 - Long Turn'),
        (3, 'Part 3 - Discussion'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    part = models.IntegerField(choices=PART_CHOICES, verbose_name='部分')
    category = models.CharField(max_length=100, blank=True, verbose_name='分类')
    topic = models.CharField(max_length=255, verbose_name='话题')
    questions = models.JSONField(default=list, verbose_name='问题列表')
    sample_answers = models.JSONField(default=list, blank=True, verbose_name='范例答案')
    vocabulary = models.JSONField(default=list, blank=True, verbose_name='词汇列表')
    grammar_points = models.JSONField(default=list, blank=True, verbose_name='语法要点')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'speaking_topics'
        verbose_name = '口语话题'
        verbose_name_plural = '口语话题'
        ordering = ['part', '-created_at']

    def __str__(self):
        return f"Part {self.part} - {self.topic}"


class SpeakingPractice(models.Model):
    """口语练习记录模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='speaking_practices',
        verbose_name='用户'
    )
    topic = models.ForeignKey(
        SpeakingTopic,
        on_delete=models.CASCADE,
        related_name='practices',
        verbose_name='话题'
    )
    part = models.IntegerField(verbose_name='部分')
    duration = models.IntegerField(verbose_name='时长(秒)')
    audio_url = models.CharField(max_length=500, blank=True, verbose_name='音频URL')
    transcription = models.TextField(blank=True, verbose_name='转录文本')

    # 四维评分
    fluency_score = models.FloatField(null=True, blank=True, verbose_name='流利度(0-9)')
    lexical_score = models.FloatField(null=True, blank=True, verbose_name='词汇(0-9)')
    grammar_score = models.FloatField(null=True, blank=True, verbose_name='语法(0-9)')
    pronunciation_score = models.FloatField(null=True, blank=True, verbose_name='发音(0-9)')
    overall_score = models.FloatField(null=True, blank=True, verbose_name='总分(0-9)')

    feedback = models.JSONField(default=dict, blank=True, verbose_name='详细反馈')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='练习时间')

    class Meta:
        db_table = 'speaking_practice'
        verbose_name = '口语练习记录'
        verbose_name_plural = '口语练习记录'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        score = f" ({self.overall_score})" if self.overall_score else ""
        return f"{self.user.username} - {self.topic.topic}{score}"

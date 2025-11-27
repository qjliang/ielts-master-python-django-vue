"""Reading models"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class ReadingPassage(models.Model):
    """阅读文章模型"""

    TYPE_CHOICES = [
        ('academic', 'Academic'),
        ('general', 'General Training'),
    ]

    DIFFICULTY_CHOICES = [
        (1, 'Easy'),
        (2, 'Medium'),
        (3, 'Hard'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255, verbose_name='标题')
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name='类型')
    level = models.IntegerField(choices=DIFFICULTY_CHOICES, default=1, verbose_name='难度等级')
    content = models.TextField(verbose_name='文章内容')
    word_count = models.IntegerField(null=True, blank=True, verbose_name='字数')
    topics = models.JSONField(default=list, blank=True, verbose_name='话题标签')
    questions = models.JSONField(default=list, verbose_name='问题列表')
    answers = models.JSONField(default=list, verbose_name='正确答案')
    time_limit = models.IntegerField(default=20, verbose_name='时间限制(分钟)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'reading_passages'
        verbose_name = '阅读文章'
        verbose_name_plural = '阅读文章'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_type_display()})"


class ReadingPractice(models.Model):
    """阅读练习记录模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reading_practices',
        verbose_name='用户'
    )
    passage = models.ForeignKey(
        ReadingPassage,
        on_delete=models.CASCADE,
        related_name='practices',
        verbose_name='文章'
    )
    score = models.FloatField(verbose_name='分数(0-9)')
    correct_answers = models.IntegerField(verbose_name='正确答案数')
    total_questions = models.IntegerField(verbose_name='总题数')
    duration = models.IntegerField(verbose_name='用时(秒)')
    user_answers = models.JSONField(default=dict, verbose_name='用户答案')
    feedback = models.JSONField(default=dict, blank=True, verbose_name='详细反馈')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='完成时间')

    class Meta:
        db_table = 'reading_practice'
        verbose_name = '阅读练习记录'
        verbose_name_plural = '阅读练习记录'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.passage.title} ({self.score})"

    @property
    def accuracy(self):
        """计算准确率"""
        if self.total_questions == 0:
            return 0
        return (self.correct_answers / self.total_questions) * 100

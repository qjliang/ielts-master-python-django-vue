"""Writing models"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class WritingTask(models.Model):
    """写作任务模型"""

    TASK_TYPE_CHOICES = [
        (1, 'Task 1'),
        (2, 'Task 2'),
    ]

    CATEGORY_CHOICES = [
        ('letter', 'Letter'),
        ('report', 'Report'),
        ('opinion', 'Opinion'),
        ('problem_solution', 'Problem-Solution'),
        ('discussion', 'Discussion'),
        ('advantages_disadvantages', 'Advantages-Disadvantages'),
    ]

    DIFFICULTY_CHOICES = [
        (1, 'Easy'),
        (2, 'Medium'),
        (3, 'Hard'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    task_type = models.IntegerField(choices=TASK_TYPE_CHOICES, verbose_name='任务类型')
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, verbose_name='类别')
    prompt = models.TextField(verbose_name='写作提示')
    requirements = models.JSONField(default=dict, blank=True, verbose_name='要求')
    sample_answer = models.JSONField(default=dict, blank=True, verbose_name='范文')
    key_vocabulary = models.JSONField(default=list, blank=True, verbose_name='关键词汇')
    grammar_patterns = models.JSONField(default=list, blank=True, verbose_name='语法模式')
    time_limit = models.IntegerField(default=40, verbose_name='时间限制(分钟)')
    difficulty = models.IntegerField(choices=DIFFICULTY_CHOICES, default=2, verbose_name='难度等级')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'writing_tasks'
        verbose_name = '写作任务'
        verbose_name_plural = '写作任务'
        ordering = ['-created_at']

    def __str__(self):
        return f"Task {self.task_type} - {self.get_category_display()}"


class WritingSubmission(models.Model):
    """写作提交记录模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='writing_submissions',
        verbose_name='用户'
    )
    task = models.ForeignKey(
        WritingTask,
        on_delete=models.CASCADE,
        related_name='submissions',
        verbose_name='任务'
    )
    task_type = models.IntegerField(verbose_name='任务类型')
    content = models.TextField(verbose_name='写作内容')
    word_count = models.IntegerField(verbose_name='字数')
    duration = models.IntegerField(verbose_name='用时(秒)')
    ai_feedback = models.JSONField(default=dict, blank=True, verbose_name='AI反馈')

    # 四维评分
    overall_score = models.FloatField(verbose_name='总分(0-9)')
    task_achievement_score = models.FloatField(verbose_name='任务完成度(0-9)')
    coherence_cohesion_score = models.FloatField(verbose_name='连贯性(0-9)')
    lexical_resource_score = models.FloatField(verbose_name='词汇资源(0-9)')
    grammar_accuracy_score = models.FloatField(verbose_name='语法准确性(0-9)')

    suggestions = models.JSONField(default=list, blank=True, verbose_name='改进建议')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='提交时间')

    class Meta:
        db_table = 'writing_submissions'
        verbose_name = '写作提交记录'
        verbose_name_plural = '写作提交记录'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - Task {self.task_type} ({self.overall_score})"

    @property
    def performance_breakdown(self):
        """性能分析"""
        return {
            'task_achievement': self.task_achievement_score,
            'coherence_cohesion': self.coherence_cohesion_score,
            'lexical_resource': self.lexical_resource_score,
            'grammar_accuracy': self.grammar_accuracy_score,
        }

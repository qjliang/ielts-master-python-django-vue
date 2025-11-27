"""Vocabulary models"""
import uuid
from django.db import models
from django.conf import settings
from datetime import date, timedelta


class Vocabulary(models.Model):
    """词汇表模型"""

    CATEGORY_CHOICES = [
        ('academic', 'Academic'),
        ('general', 'General'),
        ('business', 'Business'),
        ('technology', 'Technology'),
        ('science', 'Science'),
        ('arts', 'Arts & Humanities'),
        ('daily', 'Daily Life'),
        ('idioms', 'Idioms & Phrases'),
    ]

    DIFFICULTY_CHOICES = [
        (1, 'Easy'),
        (2, 'Medium'),
        (3, 'Hard'),
        (4, 'Advanced'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    word = models.CharField(max_length=100, unique=True, db_index=True)
    meaning = models.TextField(help_text='中文释义')
    definition = models.TextField(help_text='English definition')
    pronunciation = models.CharField(max_length=100, blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='general')
    difficulty = models.IntegerField(choices=DIFFICULTY_CHOICES, default=2)

    # Examples and usage
    example_sentences = models.JSONField(default=list, help_text='例句列表')
    synonyms = models.JSONField(default=list, help_text='同义词')
    antonyms = models.JSONField(default=list, help_text='反义词')
    collocations = models.JSONField(default=list, help_text='常用搭配')

    # Word forms
    word_forms = models.JSONField(default=dict, help_text='词性变化 {noun: "", verb: "", adjective: ""}')

    # Additional info
    notes = models.TextField(blank=True, help_text='备注')
    frequency_rank = models.IntegerField(null=True, blank=True, help_text='词频排名')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'vocabulary'
        ordering = ['word']
        verbose_name = 'Vocabulary'
        verbose_name_plural = 'Vocabulary'

    def __str__(self):
        return f"{self.word} - {self.meaning}"


class UserVocabulary(models.Model):
    """用户词汇学习进度模型"""

    STATUS_CHOICES = [
        ('new', 'New'),
        ('learning', 'Learning'),
        ('reviewing', 'Reviewing'),
        ('mastered', 'Mastered'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='vocabulary_progress'
    )
    vocabulary = models.ForeignKey(
        Vocabulary,
        on_delete=models.CASCADE,
        related_name='user_progress'
    )

    # Learning status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')

    # Review tracking
    review_count = models.IntegerField(default=0, help_text='复习次数')
    correct_count = models.IntegerField(default=0, help_text='正确次数')

    # Dates
    first_learned = models.DateTimeField(auto_now_add=True, help_text='首次学习时间')
    last_review = models.DateTimeField(null=True, blank=True, help_text='最后复习时间')
    next_review = models.DateField(null=True, blank=True, help_text='下次复习日期')

    # Additional tracking
    difficulty_rating = models.IntegerField(
        choices=[(1, 'Easy'), (2, 'Normal'), (3, 'Hard')],
        default=2,
        help_text='用户主观难度评价'
    )
    notes = models.TextField(blank=True, help_text='个人笔记')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_vocabulary'
        unique_together = ['user', 'vocabulary']
        ordering = ['-last_review']
        verbose_name = 'User Vocabulary Progress'
        verbose_name_plural = 'User Vocabulary Progress'

    @property
    def accuracy(self):
        """计算准确率"""
        if self.review_count == 0:
            return 0
        return round((self.correct_count / self.review_count) * 100, 1)

    @property
    def is_due_for_review(self):
        """是否到了复习时间"""
        if not self.next_review:
            return False
        return date.today() >= self.next_review

    def __str__(self):
        return f"{self.user.username} - {self.vocabulary.word} ({self.status})"

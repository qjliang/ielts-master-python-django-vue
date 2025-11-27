"""Vocabulary serializers"""
from rest_framework import serializers
from django.utils import timezone
from apps.vocabulary.models import Vocabulary, UserVocabulary
from utils.spaced_repetition import calculate_next_review, get_daily_target


class VocabularySerializer(serializers.ModelSerializer):
    """词汇序列化器"""

    category_display = serializers.CharField(source='get_category_display', read_only=True)
    difficulty_display = serializers.CharField(source='get_difficulty_display', read_only=True)

    # 用户进度（如果已登录）
    user_status = serializers.SerializerMethodField()
    user_progress = serializers.SerializerMethodField()

    class Meta:
        model = Vocabulary
        fields = [
            'id', 'word', 'meaning', 'definition', 'pronunciation',
            'category', 'category_display', 'difficulty', 'difficulty_display',
            'example_sentences', 'synonyms', 'antonyms', 'collocations',
            'word_forms', 'notes', 'frequency_rank',
            'user_status', 'user_progress',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_user_status(self, obj):
        """获取用户对该���的学习状态"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            try:
                progress = UserVocabulary.objects.get(user=request.user, vocabulary=obj)
                return progress.status
            except UserVocabulary.DoesNotExist:
                return 'new'
        return None

    def get_user_progress(self, obj):
        """获取用户对该词的学习进度"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            try:
                progress = UserVocabulary.objects.get(user=request.user, vocabulary=obj)
                return {
                    'review_count': progress.review_count,
                    'correct_count': progress.correct_count,
                    'accuracy': progress.accuracy,
                    'last_review': progress.last_review,
                    'next_review': progress.next_review,
                    'is_due': progress.is_due_for_review
                }
            except UserVocabulary.DoesNotExist:
                return None
        return None


class UserVocabularySerializer(serializers.ModelSerializer):
    """用户词汇进度序列化器"""

    vocabulary_word = serializers.CharField(source='vocabulary.word', read_only=True)
    vocabulary_meaning = serializers.CharField(source='vocabulary.meaning', read_only=True)
    vocabulary_data = VocabularySerializer(source='vocabulary', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    accuracy = serializers.ReadOnlyField()
    is_due = serializers.BooleanField(source='is_due_for_review', read_only=True)

    class Meta:
        model = UserVocabulary
        fields = [
            'id', 'vocabulary', 'vocabulary_word', 'vocabulary_meaning', 'vocabulary_data',
            'status', 'status_display', 'review_count', 'correct_count', 'accuracy',
            'first_learned', 'last_review', 'next_review', 'is_due',
            'difficulty_rating', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'review_count', 'correct_count', 'first_learned', 'created_at', 'updated_at']


class LearnVocabularySerializer(serializers.Serializer):
    """学习/复习词汇的序列化器（集成间隔重复算法）"""

    vocabulary_id = serializers.UUIDField()
    correct = serializers.BooleanField(default=True)
    difficulty_rating = serializers.IntegerField(required=False, min_value=1, max_value=3, default=2)
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate_vocabulary_id(self, value):
        """验证词汇ID"""
        try:
            Vocabulary.objects.get(id=value)
        except Vocabulary.DoesNotExist:
            raise serializers.ValidationError("Vocabulary not found")
        return value

    def save(self):
        """
        保存学习/复习记录，使用间隔重复算法计算下次复习时间
        """
        vocabulary = Vocabulary.objects.get(id=self.validated_data['vocabulary_id'])
        user = self.context['request'].user
        correct = self.validated_data['correct']
        difficulty_rating = self.validated_data.get('difficulty_rating', 2)
        notes = self.validated_data.get('notes', '')

        # 获取或创建用户词汇进度
        user_vocab, created = UserVocabulary.objects.get_or_create(
            user=user,
            vocabulary=vocabulary,
            defaults={
                'status': 'new',
                'review_count': 0,
                'correct_count': 0,
            }
        )

        # 更新复习次数和正确次数
        user_vocab.review_count += 1
        if correct:
            user_vocab.correct_count += 1

        # 使用间隔重复算法计算下次复习日期和状态
        next_review_date, new_status = calculate_next_review(
            correct=correct,
            review_count=user_vocab.review_count
        )

        # 更新状态和日期
        user_vocab.status = new_status
        user_vocab.last_review = timezone.now()
        user_vocab.next_review = next_review_date
        user_vocab.difficulty_rating = difficulty_rating
        if notes:
            user_vocab.notes = notes
        user_vocab.save()

        # 计算获得的经验值
        if created:
            # 首次学习新词获得更多经验
            exp_gained = 15
        else:
            # 复习词汇获得经验
            exp_gained = 10 if correct else 5

        # 更新用户经验值
        user_profile = user.profile
        user_profile.experience += exp_gained
        user_profile.save()

        return {
            'user_vocabulary': user_vocab,
            'exp_gained': exp_gained,
            'is_new_word': created
        }


class VocabularyStatsSerializer(serializers.Serializer):
    """词汇学习统计序列化器"""

    total_words = serializers.IntegerField()
    learned_words = serializers.IntegerField()
    mastered_words = serializers.IntegerField()
    reviewing_words = serializers.IntegerField()
    remaining_words = serializers.IntegerField()
    overall_progress = serializers.FloatField()
    overall_accuracy = serializers.FloatField()

    # 分类统计
    by_category = serializers.DictField()

    # 每日目标
    daily_goal = serializers.DictField()


class TodayLearningSerializer(serializers.Serializer):
    """今日学习任务序列化器"""

    new_words = VocabularySerializer(many=True, read_only=True)
    review_words = UserVocabularySerializer(many=True, read_only=True)
    summary = serializers.DictField()


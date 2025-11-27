"""Vocabulary views"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Q, Count, Avg
from datetime import date

from apps.vocabulary.models import Vocabulary, UserVocabulary
from apps.vocabulary.serializers import (
    VocabularySerializer,
    UserVocabularySerializer,
    LearnVocabularySerializer,
    VocabularyStatsSerializer,
    TodayLearningSerializer
)
from utils.spaced_repetition import get_daily_target


class VocabularyViewSet(viewsets.ModelViewSet):
    """词汇 ViewSet"""

    queryset = Vocabulary.objects.all()
    serializer_class = VocabularySerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['word', 'meaning', 'definition']
    ordering_fields = ['word', 'difficulty', 'frequency_rank', 'created_at']
    ordering = ['word']

    def get_permissions(self):
        """词汇列表和详情允许匿名访问"""
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        """根据查询参数过滤词汇"""
        queryset = super().get_queryset()

        # 分类过滤
        category = self.request.query_params.get('category')
        if category and category != 'all':
            queryset = queryset.filter(category=category)

        # 难度过滤
        difficulty = self.request.query_params.get('difficulty')
        if difficulty and difficulty != 'all':
            queryset = queryset.filter(difficulty=int(difficulty))

        # 用户学习状态过滤（需要登录）
        user_status = self.request.query_params.get('status')
        if user_status and user_status != 'all' and self.request.user.is_authenticated:
            if user_status == 'new':
                # 未学习的词汇
                learned_ids = UserVocabulary.objects.filter(
                    user=self.request.user
                ).values_list('vocabulary_id', flat=True)
                queryset = queryset.exclude(id__in=learned_ids)
            else:
                # 已学习的词汇（特定状态）
                learned_ids = UserVocabulary.objects.filter(
                    user=self.request.user,
                    status=user_status
                ).values_list('vocabulary_id', flat=True)
                queryset = queryset.filter(id__in=learned_ids)

        return queryset

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def today_learning(self, request):
        """获取今日学习任务（新词 + 复习词）"""
        user = request.user

        # 获取新词（每天最多20个新词）
        learned_ids = UserVocabulary.objects.filter(user=user).values_list('vocabulary_id', flat=True)
        new_words = Vocabulary.objects.exclude(id__in=learned_ids).order_by('difficulty', 'word')[:20]

        # 获取需要复习的词（基于间隔重复算法）
        today = date.today()
        review_progress = UserVocabulary.objects.filter(
            user=user,
            next_review__lte=today,
            status__in=['learning', 'reviewing']  # 排除已掌握的词
        ).select_related('vocabulary').order_by('next_review')[:30]

        # 序列化数据
        new_words_data = VocabularySerializer(new_words, many=True, context={'request': request}).data
        review_words_data = UserVocabularySerializer(review_progress, many=True).data

        summary = {
            'new_words_count': len(new_words_data),
            'review_words_count': len(review_words_data),
            'total_for_today': len(new_words_data) + len(review_words_data)
        }

        data = {
            'new_words': new_words_data,
            'review_words': review_words_data,
            'summary': summary
        }

        serializer = TodayLearningSerializer(data)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def learn(self, request, pk=None):
        """学习/复习单词（集成间隔重复算法）"""
        vocabulary = self.get_object()

        # 添加 vocabulary_id 到请求数据
        data = {**request.data, 'vocabulary_id': str(vocabulary.id)}

        serializer = LearnVocabularySerializer(data=data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        result = serializer.save()

        return Response({
            'success': True,
            'message': 'Great job!' if request.data.get('correct', True) else 'Keep practicing!',
            'data': {
                'vocabulary': VocabularySerializer(vocabulary, context={'request': request}).data,
                'progress': UserVocabularySerializer(result['user_vocabulary']).data,
                'exp_gained': result['exp_gained'],
                'is_new_word': result['is_new_word']
            }
        }, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def stats(self, request):
        """获���词汇学习统计"""
        user = request.user

        # 总词汇数
        total_words = Vocabulary.objects.count()

        # 已学习词汇数
        learned_words = UserVocabulary.objects.filter(user=user).count()

        # 已掌握词汇数
        mastered_words = UserVocabulary.objects.filter(user=user, status='mastered').count()

        # 复习中词汇数
        reviewing_words = UserVocabulary.objects.filter(user=user, status='reviewing').count()

        # 剩余词汇数
        remaining_words = total_words - learned_words

        # 总体进度百分比
        overall_progress = round((learned_words / total_words * 100), 1) if total_words > 0 else 0

        # 总体准确率
        user_progress = UserVocabulary.objects.filter(user=user, review_count__gt=0)
        if user_progress.exists():
            total_correct = sum(p.correct_count for p in user_progress)
            total_reviews = sum(p.review_count for p in user_progress)
            overall_accuracy = round((total_correct / total_reviews * 100), 1) if total_reviews > 0 else 0
        else:
            overall_accuracy = 0

        # 分类统计
        by_category = {}
        for category, label in Vocabulary.CATEGORY_CHOICES:
            total = Vocabulary.objects.filter(category=category).count()
            learned = UserVocabulary.objects.filter(
                user=user,
                vocabulary__category=category
            ).count()
            by_category[category] = {
                'label': label,
                'total': total,
                'learned': learned,
                'progress': round((learned / total * 100), 1) if total > 0 else 0
            }

        # 每日学习目标
        daily_goal = get_daily_target()

        stats_data = {
            'total_words': total_words,
            'learned_words': learned_words,
            'mastered_words': mastered_words,
            'reviewing_words': reviewing_words,
            'remaining_words': remaining_words,
            'overall_progress': overall_progress,
            'overall_accuracy': overall_accuracy,
            'by_category': by_category,
            'daily_goal': daily_goal
        }

        serializer = VocabularyStatsSerializer(stats_data)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_progress(self, request):
        """获取我的学习进度列表"""
        user = request.user

        # 获取查询参数
        status_filter = request.query_params.get('status', 'all')

        queryset = UserVocabulary.objects.filter(user=user).select_related('vocabulary')

        if status_filter != 'all':
            queryset = queryset.filter(status=status_filter)

        # 分页
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = UserVocabularySerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = UserVocabularySerializer(queryset, many=True)
        return Response(serializer.data)


class UserVocabularyViewSet(viewsets.ModelViewSet):
    """用户词汇进度 ViewSet"""

    serializer_class = UserVocabularySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """只返回当前用户的词汇进度"""
        return UserVocabulary.objects.filter(user=self.request.user).select_related('vocabulary')

    def perform_create(self, serializer):
        """创建时自动关联当前用户"""
        serializer.save(user=self.request.user)


"""Writing views"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Avg, Count

from apps.writing.models import WritingTask, WritingSubmission
from apps.writing.serializers import (
    WritingTaskSerializer,
    WritingSubmissionSerializer,
    WritingSubmissionCreateSerializer,
    WritingStatsSerializer
)


class WritingTaskViewSet(viewsets.ModelViewSet):
    """写作任务 ViewSet"""

    queryset = WritingTask.objects.all()
    serializer_class = WritingTaskSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['prompt', 'category']
    ordering_fields = ['created_at', 'difficulty', 'task_type']
    ordering = ['-created_at']

    def get_permissions(self):
        """写作任务列表和详情允许匿名访问"""
        if self.action in ['list', 'retrieve', 'random']:
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        """根据查询参数过滤写作任务"""
        queryset = super().get_queryset()

        # 任务类型过滤 (1 = Task 1, 2 = Task 2)
        task_type = self.request.query_params.get('task_type')
        if task_type:
            queryset = queryset.filter(task_type=int(task_type))

        # 分类过滤
        category = self.request.query_params.get('category')
        if category and category != 'all':
            queryset = queryset.filter(category=category)

        # 难度过滤
        difficulty = self.request.query_params.get('difficulty')
        if difficulty and difficulty != 'all':
            queryset = queryset.filter(difficulty=int(difficulty))

        return queryset

    @action(detail=False, methods=['get'])
    def random(self, request):
        """获取随机写作任务"""
        # 获取过滤参数
        task_type = request.query_params.get('task_type')
        difficulty = request.query_params.get('difficulty')

        queryset = self.get_queryset()

        if task_type:
            queryset = queryset.filter(task_type=int(task_type))

        if difficulty and difficulty != 'all':
            queryset = queryset.filter(difficulty=int(difficulty))

        # 随机选择一个任务
        if queryset.exists():
            task = queryset.order_by('?').first()
            serializer = self.get_serializer(task)
            return Response(serializer.data)
        else:
            return Response(
                {'detail': 'No tasks found matching criteria'},
                status=status.HTTP_404_NOT_FOUND
            )


class WritingSubmissionViewSet(viewsets.ModelViewSet):
    """写作提交记录 ViewSet"""

    serializer_class = WritingSubmissionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'overall_score']
    ordering = ['-created_at']

    def get_queryset(self):
        """只返回当前用户的写作提交记录"""
        queryset = WritingSubmission.objects.filter(user=self.request.user).select_related('task')

        # 任务类型过滤
        task_type = self.request.query_params.get('task_type')
        if task_type:
            queryset = queryset.filter(task_type=int(task_type))

        return queryset

    def get_serializer_class(self):
        """根据 action 返回不同的 serializer"""
        if self.action == 'create':
            return WritingSubmissionCreateSerializer
        return WritingSubmissionSerializer

    def perform_create(self, serializer):
        """创建提交时自动关联当前用户"""
        # WritingSubmissionCreateSerializer 会自动调用 AI 评分引擎
        serializer.save()

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """获取写作统计"""
        user = request.user

        submissions = WritingSubmission.objects.filter(user=user)

        if not submissions.exists():
            return Response({
                'total_submissions': 0,
                'average_overall_score': 0,
                'average_word_count': 0,
                'total_time_spent': 0,
                'best_score': 0,
                'avg_task_achievement': 0,
                'avg_coherence_cohesion': 0,
                'avg_lexical_resource': 0,
                'avg_grammar_accuracy': 0,
                'recent_submissions': [],
                'score_trend': []
            })

        total_submissions = submissions.count()
        average_overall_score = submissions.aggregate(Avg('overall_score'))['overall_score__avg'] or 0
        average_word_count = int(submissions.aggregate(Avg('word_count'))['word_count__avg'] or 0)
        total_time_spent = sum(s.duration for s in submissions)
        best_score = submissions.order_by('-overall_score').first().overall_score

        # 四维平均分
        avg_task_achievement = submissions.aggregate(Avg('task_achievement_score'))['task_achievement_score__avg'] or 0
        avg_coherence_cohesion = submissions.aggregate(Avg('coherence_cohesion_score'))['coherence_cohesion_score__avg'] or 0
        avg_lexical_resource = submissions.aggregate(Avg('lexical_resource_score'))['lexical_resource_score__avg'] or 0
        avg_grammar_accuracy = submissions.aggregate(Avg('grammar_accuracy_score'))['grammar_accuracy_score__avg'] or 0

        # 最近提交
        recent_submissions = submissions.order_by('-created_at')[:10]
        recent_serializer = WritingSubmissionSerializer(recent_submissions, many=True)

        # 分数趋势（最近20次）
        recent_for_trend = submissions.order_by('-created_at')[:20]
        score_trend = [
            {
                'date': s.created_at.strftime('%Y-%m-%d'),
                'score': float(s.overall_score),
                'task_type': s.task_type
            }
            for s in reversed(recent_for_trend)
        ]

        stats_data = {
            'total_submissions': total_submissions,
            'average_overall_score': round(average_overall_score, 1),
            'average_word_count': average_word_count,
            'total_time_spent': total_time_spent,
            'best_score': float(best_score),
            'avg_task_achievement': round(avg_task_achievement, 1),
            'avg_coherence_cohesion': round(avg_coherence_cohesion, 1),
            'avg_lexical_resource': round(avg_lexical_resource, 1),
            'avg_grammar_accuracy': round(avg_grammar_accuracy, 1),
            'recent_submissions': recent_serializer.data,
            'score_trend': score_trend
        }

        serializer = WritingStatsSerializer(stats_data)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def feedback(self, request, pk=None):
        """获取详细的 AI 反馈"""
        submission = self.get_object()

        return Response({
            'submission_id': str(submission.id),
            'overall_score': float(submission.overall_score),
            'scores': {
                'task_achievement': float(submission.task_achievement_score),
                'coherence_cohesion': float(submission.coherence_cohesion_score),
                'lexical_resource': float(submission.lexical_resource_score),
                'grammar_accuracy': float(submission.grammar_accuracy_score),
            },
            'feedback': submission.ai_feedback,
            'suggestions': submission.suggestions,
            'word_count': submission.word_count,
            'duration': submission.duration
        })

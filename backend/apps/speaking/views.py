"""Speaking views"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Avg

from apps.speaking.models import SpeakingTopic, SpeakingPractice
from apps.speaking.serializers import (
    SpeakingTopicSerializer,
    SpeakingPracticeSerializer,
    SpeakingPracticeCreateSerializer,
    SpeakingStatsSerializer
)


class SpeakingTopicViewSet(viewsets.ModelViewSet):
    """口语话题 ViewSet"""

    queryset = SpeakingTopic.objects.all()
    serializer_class = SpeakingTopicSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['topic', 'category']
    ordering_fields = ['part', 'created_at']
    ordering = ['part', '-created_at']

    def get_permissions(self):
        """话题列表和详情允许匿名访问"""
        if self.action in ['list', 'retrieve', 'random']:
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        """根据查询参数过滤话题"""
        queryset = super().get_queryset()

        # 部分过滤
        part = self.request.query_params.get('part')
        if part:
            queryset = queryset.filter(part=int(part))

        # 分类过滤
        category = self.request.query_params.get('category')
        if category and category != 'all':
            queryset = queryset.filter(category=category)

        return queryset

    @action(detail=False, methods=['get'])
    def random(self, request):
        """获取随机口语话题"""
        part = request.query_params.get('part')

        queryset = self.get_queryset()

        if part:
            queryset = queryset.filter(part=int(part))

        # 随机选择一个话题
        if queryset.exists():
            topic = queryset.order_by('?').first()
            serializer = self.get_serializer(topic)
            return Response(serializer.data)
        else:
            return Response(
                {'detail': 'No topics found matching criteria'},
                status=status.HTTP_404_NOT_FOUND
            )


class SpeakingPracticeViewSet(viewsets.ModelViewSet):
    """口语练习记录 ViewSet"""

    serializer_class = SpeakingPracticeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'overall_score']
    ordering = ['-created_at']

    def get_queryset(self):
        """只返回当前用户的口语练习记录"""
        queryset = SpeakingPractice.objects.filter(user=self.request.user).select_related('topic')

        # 部分过滤
        part = self.request.query_params.get('part')
        if part:
            queryset = queryset.filter(part=int(part))

        return queryset

    def get_serializer_class(self):
        """根据 action 返回不同的 serializer"""
        if self.action == 'create':
            return SpeakingPracticeCreateSerializer
        return SpeakingPracticeSerializer

    def perform_create(self, serializer):
        """创建练习记录"""
        serializer.save()

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """获取口语统计"""
        user = request.user

        practices = SpeakingPractice.objects.filter(user=user)

        if not practices.exists():
            return Response({
                'total_practices': 0,
                'average_overall_score': 0,
                'total_time_spent': 0,
                'best_score': 0,
                'avg_fluency': 0,
                'avg_lexical': 0,
                'avg_grammar': 0,
                'avg_pronunciation': 0,
                'by_part': {},
                'recent_practices': [],
                'score_trend': []
            })

        total_practices = practices.count()
        average_overall_score = practices.aggregate(Avg('overall_score'))['overall_score__avg'] or 0
        total_time_spent = sum(p.duration for p in practices)
        best_score = practices.order_by('-overall_score').first().overall_score or 0

        # 四维平均分
        avg_fluency = practices.aggregate(Avg('fluency_score'))['fluency_score__avg'] or 0
        avg_lexical = practices.aggregate(Avg('lexical_score'))['lexical_score__avg'] or 0
        avg_grammar = practices.aggregate(Avg('grammar_score'))['grammar_score__avg'] or 0
        avg_pronunciation = practices.aggregate(Avg('pronunciation_score'))['pronunciation_score__avg'] or 0

        # 按部分统计
        by_part = {}
        for part in [1, 2, 3]:
            part_practices = practices.filter(part=part)
            if part_practices.exists():
                by_part[f'part_{part}'] = {
                    'part': part,
                    'count': part_practices.count(),
                    'average_score': part_practices.aggregate(Avg('overall_score'))['overall_score__avg'] or 0
                }

        # 最近练习
        recent_practices = practices.order_by('-created_at')[:10]
        recent_serializer = SpeakingPracticeSerializer(recent_practices, many=True)

        # 分数趋势（最近20次）
        recent_for_trend = practices.order_by('-created_at')[:20]
        score_trend = [
            {
                'date': p.created_at.strftime('%Y-%m-%d'),
                'score': float(p.overall_score) if p.overall_score else 0,
                'part': p.part
            }
            for p in reversed(recent_for_trend)
        ]

        stats_data = {
            'total_practices': total_practices,
            'average_overall_score': round(average_overall_score, 1),
            'total_time_spent': total_time_spent,
            'best_score': float(best_score),
            'avg_fluency': round(avg_fluency, 1),
            'avg_lexical': round(avg_lexical, 1),
            'avg_grammar': round(avg_grammar, 1),
            'avg_pronunciation': round(avg_pronunciation, 1),
            'by_part': by_part,
            'recent_practices': recent_serializer.data,
            'score_trend': score_trend
        }

        serializer = SpeakingStatsSerializer(stats_data)
        return Response(serializer.data)

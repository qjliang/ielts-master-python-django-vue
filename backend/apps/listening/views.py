"""Listening views"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Avg

from apps.listening.models import ListeningMaterial, ListeningPractice
from apps.listening.serializers import (
    ListeningMaterialSerializer,
    ListeningPracticeSerializer,
    ListeningPracticeCreateSerializer,
    ListeningStatsSerializer
)


class ListeningMaterialViewSet(viewsets.ModelViewSet):
    """听力材料 ViewSet"""

    queryset = ListeningMaterial.objects.all()
    serializer_class = ListeningMaterialSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'topics']
    ordering_fields = ['created_at', 'level', 'duration']
    ordering = ['-created_at']

    def get_permissions(self):
        """材料列表和详情允许匿名访问"""
        if self.action in ['list', 'retrieve', 'random']:
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        """根据查询参数过滤材料"""
        queryset = super().get_queryset()

        # 类型过滤
        material_type = self.request.query_params.get('type')
        if material_type and material_type != 'all':
            queryset = queryset.filter(type=material_type)

        # 难度过滤
        level = self.request.query_params.get('level')
        if level and level != 'all':
            queryset = queryset.filter(level=int(level))

        # 口音过滤
        accent = self.request.query_params.get('accent')
        if accent and accent != 'all':
            queryset = queryset.filter(accent=accent)

        return queryset

    @action(detail=False, methods=['get'])
    def random(self, request):
        """获取随机听力材料"""
        queryset = self.get_queryset()

        if queryset.exists():
            material = queryset.order_by('?').first()
            serializer = self.get_serializer(material)
            return Response(serializer.data)
        else:
            return Response(
                {'detail': 'No materials found matching criteria'},
                status=status.HTTP_404_NOT_FOUND
            )


class ListeningPracticeViewSet(viewsets.ModelViewSet):
    """听力练习记录 ViewSet"""

    serializer_class = ListeningPracticeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'score']
    ordering = ['-created_at']

    def get_queryset(self):
        """只返回当前用户的听力练习记录"""
        return ListeningPractice.objects.filter(user=self.request.user).select_related('material')

    def get_serializer_class(self):
        """根据 action 返回不同的 serializer"""
        if self.action == 'create':
            return ListeningPracticeCreateSerializer
        return ListeningPracticeSerializer

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """获取听力统计"""
        user = request.user
        practices = ListeningPractice.objects.filter(user=user)

        if not practices.exists():
            return Response({
                'total_practices': 0,
                'average_score': 0,
                'average_accuracy': 0,
                'total_time_spent': 0,
                'best_score': 0,
                'by_type': {},
                'recent_practices': [],
                'score_trend': []
            })

        total_practices = practices.count()
        average_score = practices.aggregate(Avg('score'))['score__avg'] or 0
        average_accuracy = sum(p.accuracy for p in practices) / total_practices
        total_time_spent = sum(p.duration for p in practices)
        best_score = practices.order_by('-score').first().score

        # 按类型统计
        by_type = {}
        for mat_type, type_display in ListeningMaterial.TYPE_CHOICES:
            type_practices = practices.filter(material__type=mat_type)
            if type_practices.exists():
                by_type[mat_type] = {
                    'type_display': type_display,
                    'count': type_practices.count(),
                    'average_accuracy': sum(p.accuracy for p in type_practices) / type_practices.count()
                }

        # 最近练习
        recent_practices = practices.order_by('-created_at')[:10]
        recent_serializer = ListeningPracticeSerializer(recent_practices, many=True)

        # 分数趋势
        recent_for_trend = practices.order_by('-created_at')[:20]
        score_trend = [
            {
                'date': p.created_at.strftime('%Y-%m-%d'),
                'score': float(p.score),
                'type': p.material.type
            }
            for p in reversed(recent_for_trend)
        ]

        stats_data = {
            'total_practices': total_practices,
            'average_score': round(average_score, 1),
            'average_accuracy': round(average_accuracy, 1),
            'total_time_spent': total_time_spent,
            'best_score': float(best_score),
            'by_type': by_type,
            'recent_practices': recent_serializer.data,
            'score_trend': score_trend
        }

        serializer = ListeningStatsSerializer(stats_data)
        return Response(serializer.data)

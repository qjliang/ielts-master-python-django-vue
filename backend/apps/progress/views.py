"""Progress views"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Avg, Count
from datetime import date, datetime, timedelta

from apps.progress.models import DailyPlan, LearningSession, StudyStatistics
from apps.progress.serializers import (
    DailyPlanSerializer,
    LearningSessionSerializer,
    StudyStatisticsSerializer
)


class DailyPlanViewSet(viewsets.ModelViewSet):
    """每日计划 ViewSet"""

    serializer_class = DailyPlanSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['date']
    ordering = ['-date']

    def get_queryset(self):
        """只返回当前用户的每日计划"""
        return DailyPlan.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """创建每日计划"""
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def today(self, request):
        """获取今日计划"""
        today = date.today()
        plan, created = DailyPlan.objects.get_or_create(
            user=request.user,
            date=today,
            defaults={
                'vocabulary_goal': 20,
                'reading_goal': 1,
                'writing_goal': 1,
                'speaking_goal': 1,
                'listening_goal': 1,
                'phase': 'flexible'
            }
        )

        serializer = self.get_serializer(plan)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def update_progress(self, request, pk=None):
        """更新计划进度"""
        plan = self.get_object()

        # 更新完成百分比
        completion_data = request.data.get('completion', {})
        total_goals = (
            plan.vocabulary_goal + plan.reading_goal + plan.writing_goal +
            plan.speaking_goal + plan.listening_goal
        )

        if total_goals > 0:
            completed = sum(completion_data.values())
            plan.completion_percentage = min(100, int((completed / total_goals) * 100))
            plan.is_completed = plan.completion_percentage >= 100
            plan.save()

        serializer = self.get_serializer(plan)
        return Response(serializer.data)


class LearningSessionViewSet(viewsets.ModelViewSet):
    """学习会话 ViewSet"""

    serializer_class = LearningSessionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['start_time']
    ordering = ['-start_time']

    def get_queryset(self):
        """只返回当前用户的学习会话"""
        queryset = LearningSession.objects.filter(user=self.request.user)

        # 类型过滤
        session_type = self.request.query_params.get('type')
        if session_type:
            queryset = queryset.filter(session_type=session_type)

        # 日期范围过滤
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')

        if start_date:
            queryset = queryset.filter(start_time__gte=start_date)
        if end_date:
            queryset = queryset.filter(start_time__lte=end_date)

        return queryset

    def perform_create(self, serializer):
        """创建学习会话"""
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['post'])
    def start_session(self, request):
        """开始学习会话"""
        session_type = request.data.get('session_type')

        if not session_type:
            return Response(
                {'detail': 'session_type is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        session = LearningSession.objects.create(
            user=request.user,
            session_type=session_type,
            start_time=datetime.now()
        )

        serializer = self.get_serializer(session)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def end_session(self, request, pk=None):
        """结束学习会话"""
        session = self.get_object()

        if session.end_time:
            return Response(
                {'detail': 'Session already ended'},
                status=status.HTTP_400_BAD_REQUEST
            )

        end_time = datetime.now()
        session.end_time = end_time

        # 计算时长
        if session.start_time:
            duration = (end_time - session.start_time).total_seconds()
            session.duration = int(duration)

        # 更新其他数据
        session.xp_earned = request.data.get('xp_earned', 0)
        session.coins_earned = request.data.get('coins_earned', 0)
        session.items_completed = request.data.get('items_completed', 0)
        session.details = request.data.get('details', {})
        session.notes = request.data.get('notes', '')
        session.save()

        serializer = self.get_serializer(session)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """获取学习会话汇总"""
        sessions = self.get_queryset()

        # 总学习时间（分钟）
        total_duration = sessions.aggregate(Sum('duration'))['duration__sum'] or 0
        total_minutes = round(total_duration / 60, 1)

        # 总经验和金币
        total_xp = sessions.aggregate(Sum('xp_earned'))['xp_earned__sum'] or 0
        total_coins = sessions.aggregate(Sum('coins_earned'))['coins_earned__sum'] or 0

        # 按类型统计
        by_type = {}
        for session_type, type_display in LearningSession.SESSION_TYPE_CHOICES:
            type_sessions = sessions.filter(session_type=session_type)
            if type_sessions.exists():
                type_duration = type_sessions.aggregate(Sum('duration'))['duration__sum'] or 0
                by_type[session_type] = {
                    'type_display': type_display,
                    'count': type_sessions.count(),
                    'total_minutes': round(type_duration / 60, 1)
                }

        return Response({
            'total_sessions': sessions.count(),
            'total_minutes': total_minutes,
            'total_xp': total_xp,
            'total_coins': total_coins,
            'by_type': by_type
        })


class StudyStatisticsViewSet(viewsets.ReadOnlyModelViewSet):
    """学习统计 ViewSet"""

    serializer_class = StudyStatisticsSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['period']
    ordering = ['-period']

    def get_queryset(self):
        """只返回当前用户的学习统计"""
        queryset = StudyStatistics.objects.filter(user=self.request.user)

        # 周期类型过滤
        period_type = self.request.query_params.get('type')
        if period_type:
            queryset = queryset.filter(period_type=period_type)

        return queryset

    @action(detail=False, methods=['get'])
    def current_week(self, request):
        """获取本周统计"""
        today = date.today()
        # 计算当前周的ISO周号
        year, week_num, _ = today.isocalendar()
        period = f"{year}-W{week_num:02d}"

        stats, created = StudyStatistics.objects.get_or_create(
            user=request.user,
            period_type='weekly',
            period=period,
            defaults={'total_study_time': 0, 'total_sessions': 0}
        )

        serializer = self.get_serializer(stats)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def current_month(self, request):
        """获取本月统计"""
        today = date.today()
        period = today.strftime('%Y-%m')

        stats, created = StudyStatistics.objects.get_or_create(
            user=request.user,
            period_type='monthly',
            period=period,
            defaults={'total_study_time': 0, 'total_sessions': 0}
        )

        serializer = self.get_serializer(stats)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def overview(self, request):
        """获取总体概览"""
        user = request.user

        # 总学习时间
        total_stats = StudyStatistics.objects.filter(user=user).aggregate(
            total_time=Sum('total_study_time'),
            total_sessions=Sum('total_sessions'),
            total_xp=Sum('xp_earned'),
            total_coins=Sum('coins_earned')
        )

        # 最近一周的统计
        week_ago = date.today() - timedelta(days=7)
        recent_sessions = LearningSession.objects.filter(
            user=user,
            start_time__gte=week_ago
        )

        recent_duration = recent_sessions.aggregate(Sum('duration'))['duration__sum'] or 0
        recent_minutes = round(recent_duration / 60, 1)

        # 各模块平均分数
        from apps.reading.models import ReadingPractice
        from apps.writing.models import WritingPractice
        from apps.speaking.models import SpeakingPractice
        from apps.listening.models import ListeningPractice

        reading_avg = ReadingPractice.objects.filter(user=user).aggregate(
            Avg('score')
        )['score__avg'] or 0

        writing_avg = WritingPractice.objects.filter(user=user).aggregate(
            Avg('overall_score')
        )['overall_score__avg'] or 0

        speaking_avg = SpeakingPractice.objects.filter(user=user).aggregate(
            Avg('overall_score')
        )['overall_score__avg'] or 0

        listening_avg = ListeningPractice.objects.filter(user=user).aggregate(
            Avg('score')
        )['score__avg'] or 0

        return Response({
            'all_time': {
                'total_study_minutes': total_stats['total_time'] or 0,
                'total_sessions': total_stats['total_sessions'] or 0,
                'total_xp': total_stats['total_xp'] or 0,
                'total_coins': total_stats['total_coins'] or 0
            },
            'last_7_days': {
                'sessions': recent_sessions.count(),
                'minutes': recent_minutes
            },
            'average_scores': {
                'reading': round(reading_avg, 1),
                'writing': round(writing_avg, 1),
                'speaking': round(speaking_avg, 1),
                'listening': round(listening_avg, 1)
            }
        })

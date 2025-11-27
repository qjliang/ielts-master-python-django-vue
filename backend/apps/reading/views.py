"""Reading views"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Avg, Count
from random import sample

from apps.reading.models import ReadingPassage, ReadingPractice
from apps.reading.serializers import ReadingPassageSerializer, ReadingPracticeSerializer


class ReadingPassageViewSet(viewsets.ModelViewSet):
    """阅读文章 ViewSet"""

    queryset = ReadingPassage.objects.all()
    serializer_class = ReadingPassageSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'content', 'topics']
    ordering_fields = ['created_at', 'word_count', 'level']
    ordering = ['-created_at']

    def get_permissions(self):
        """阅读文章列表和详情允许匿名访问"""
        if self.action in ['list', 'retrieve', 'random']:
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        """根据查询参数过滤阅读文章"""
        queryset = super().get_queryset()

        # 文章类型过滤
        passage_type = self.request.query_params.get('type')
        if passage_type and passage_type != 'all':
            queryset = queryset.filter(type=passage_type)

        # 难度等级过滤
        level = self.request.query_params.get('level')
        if level and level != 'all':
            queryset = queryset.filter(level=int(level))

        # 主题过滤
        topic = self.request.query_params.get('topic')
        if topic:
            queryset = queryset.filter(topics__contains=topic)

        return queryset

    @action(detail=False, methods=['get'])
    def random(self, request):
        """获取随机阅读文章"""
        # 获取过滤参数
        passage_type = request.query_params.get('type')
        level = request.query_params.get('level')

        queryset = self.get_queryset()

        if passage_type and passage_type != 'all':
            queryset = queryset.filter(type=passage_type)

        if level and level != 'all':
            queryset = queryset.filter(level=int(level))

        # 随机选择一篇
        if queryset.exists():
            passage = queryset.order_by('?').first()
            serializer = self.get_serializer(passage)
            return Response(serializer.data)
        else:
            return Response(
                {'detail': 'No passages found matching criteria'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def submit_practice(self, request, pk=None):
        """提交阅读练习答案"""
        passage = self.get_object()
        user = request.user

        # 验证必需字段
        user_answers = request.data.get('user_answers', {})
        duration = request.data.get('duration', 0)

        if not user_answers:
            return Response(
                {'error': 'user_answers is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 计算得分
        correct_answers = 0
        total_questions = len(passage.answers)

        for q_id, correct_answer in passage.answers.items():
            user_answer = user_answers.get(q_id, '')
            if isinstance(correct_answer, list):
                # 多选题
                if user_answer in correct_answer:
                    correct_answers += 1
            else:
                # 单选题或填空题（不区分大小写）
                if str(user_answer).strip().lower() == str(correct_answer).strip().lower():
                    correct_answers += 1

        score = correct_answers  # 原始分数
        accuracy = (correct_answers / total_questions * 100) if total_questions > 0 else 0

        # 生成反馈
        feedback = self._generate_feedback(accuracy, passage.type)

        # 创建练习记录
        practice = ReadingPractice.objects.create(
            user=user,
            passage=passage,
            score=score,
            correct_answers=correct_answers,
            total_questions=total_questions,
            duration=duration,
            user_answers=user_answers,
            feedback=feedback
        )

        # 更新用户经验值
        exp_gained = int(correct_answers * 5)  # 每道题5经验
        user_profile = user.profile
        user_profile.experience += exp_gained
        user_profile.save()

        serializer = ReadingPracticeSerializer(practice)
        return Response({
            'practice': serializer.data,
            'exp_gained': exp_gained,
            'message': '练习已提交'
        }, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_practices(self, request):
        """获取我的阅读练习记录"""
        practices = ReadingPractice.objects.filter(user=request.user).select_related('passage')

        # 分页
        page = self.paginate_queryset(practices)
        if page is not None:
            serializer = ReadingPracticeSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = ReadingPracticeSerializer(practices, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def stats(self, request):
        """获取阅读统计"""
        user = request.user

        practices = ReadingPractice.objects.filter(user=user)

        if not practices.exists():
            return Response({
                'total_practices': 0,
                'average_score': 0,
                'average_accuracy': 0,
                'total_time_spent': 0,
                'best_score': 0,
                'by_type': {},
                'recent_practices': []
            })

        total_practices = practices.count()
        average_score = practices.aggregate(Avg('score'))['score__avg'] or 0
        average_accuracy = sum(p.accuracy for p in practices) / total_practices
        total_time_spent = sum(p.duration for p in practices)
        best_score = practices.order_by('-score').first().score

        # 按类型统计
        by_type = {}
        for passage_type, type_display in ReadingPassage.TYPE_CHOICES:
            type_practices = practices.filter(passage__type=passage_type)
            if type_practices.exists():
                by_type[passage_type] = {
                    'type_display': type_display,
                    'count': type_practices.count(),
                    'average_accuracy': sum(p.accuracy for p in type_practices) / type_practices.count()
                }

        # 最近练习
        recent_practices = practices.order_by('-created_at')[:10]
        recent_serializer = ReadingPracticeSerializer(recent_practices, many=True)

        return Response({
            'total_practices': total_practices,
            'average_score': round(average_score, 1),
            'average_accuracy': round(average_accuracy, 1),
            'total_time_spent': total_time_spent,
            'best_score': best_score,
            'by_type': by_type,
            'recent_practices': recent_serializer.data
        })

    def _generate_feedback(self, accuracy, passage_type):
        """生成反馈"""
        if accuracy >= 90:
            return f"Excellent! You have a great understanding of {passage_type} passages."
        elif accuracy >= 75:
            return f"Good job! You did well on this {passage_type} passage."
        elif accuracy >= 60:
            return f"Not bad! Keep practicing {passage_type} passages to improve."
        else:
            return f"Keep working on {passage_type} passages. Practice makes perfect!"

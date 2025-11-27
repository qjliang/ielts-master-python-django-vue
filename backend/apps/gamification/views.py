"""Gamification views"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Q, Sum
from django.utils import timezone
from datetime import date, timedelta

from apps.gamification.models import (
    AchievementCategory,
    Achievement,
    UserAchievement,
    Quest,
    UserQuest,
    RewardItem,
    UserInventory,
    ActiveBoost,
    DailyReward,
    UserDailyClaim,
    StreakHistory,
    SkillPath,
    UserSkillPath,
    StoreItem,
    PurchaseHistory,
    ActivityLog
)
from apps.gamification.serializers import (
    AchievementCategorySerializer,
    AchievementSerializer,
    UserAchievementSerializer,
    QuestSerializer,
    UserQuestSerializer,
    RewardItemSerializer,
    UserInventorySerializer,
    ActiveBoostSerializer,
    DailyRewardSerializer,
    UserDailyClaimSerializer,
    StreakHistorySerializer,
    SkillPathSerializer,
    UserSkillPathSerializer,
    StoreItemSerializer,
    PurchaseHistorySerializer,
    PurchaseItemSerializer,
    ActivityLogSerializer
)


# ==================== Achievement System ====================

class AchievementCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """成就分类 ViewSet"""

    queryset = AchievementCategory.objects.all()
    serializer_class = AchievementCategorySerializer
    permission_classes = [AllowAny]


class AchievementViewSet(viewsets.ReadOnlyModelViewSet):
    """成就 ViewSet"""

    queryset = Achievement.objects.all()
    serializer_class = AchievementSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['display_order', 'rarity', 'created_at']
    ordering = ['display_order']

    def get_queryset(self):
        """过滤成就"""
        queryset = super().get_queryset()

        # 分类过滤
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category_id=category)

        # 稀有度过滤
        rarity = self.request.query_params.get('rarity')
        if rarity:
            queryset = queryset.filter(rarity=int(rarity))

        # 隐藏秘密成就（除非用户已获得）
        if self.request.user.is_authenticated:
            queryset = queryset.filter(
                Q(is_secret=False) |
                Q(user_achievements__user=self.request.user)
            ).distinct()
        else:
            queryset = queryset.filter(is_secret=False)

        return queryset


class UserAchievementViewSet(viewsets.ReadOnlyModelViewSet):
    """用户成就 ViewSet"""

    serializer_class = UserAchievementSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['earned_at']
    ordering = ['-earned_at']

    def get_queryset(self):
        """只返回当前用户的成就"""
        return UserAchievement.objects.filter(
            user=self.request.user
        ).select_related('achievement')


# ==================== Quest System ====================

class QuestViewSet(viewsets.ReadOnlyModelViewSet):
    """任务 ViewSet"""

    serializer_class = QuestSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'difficulty']
    ordering = ['-created_at']

    def get_queryset(self):
        """获取活跃的任务"""
        queryset = Quest.objects.filter(is_active=True)

        # 类型过滤
        quest_type = self.request.query_params.get('type')
        if quest_type:
            queryset = queryset.filter(quest_type=quest_type)

        # 难度过滤
        difficulty = self.request.query_params.get('difficulty')
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)

        return queryset


class UserQuestViewSet(viewsets.ModelViewSet):
    """用户任务进度 ViewSet"""

    serializer_class = UserQuestSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['started_at', 'progress_percentage']
    ordering = ['-started_at']

    def get_queryset(self):
        """只返回当前用户的任务"""
        return UserQuest.objects.filter(
            user=self.request.user
        ).select_related('quest')

    @action(detail=False, methods=['post'])
    def activate(self, request):
        """激活任务"""
        quest_id = request.data.get('quest_id')

        if not quest_id:
            return Response(
                {'detail': 'quest_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            quest = Quest.objects.get(id=quest_id, is_active=True)
        except Quest.DoesNotExist:
            return Response(
                {'detail': 'Quest not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # 检查是否已激活
        if UserQuest.objects.filter(user=request.user, quest=quest).exists():
            return Response(
                {'detail': 'Quest already activated'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 激活任务
        user_quest = UserQuest.objects.create(
            user=request.user,
            quest=quest,
            status='active',
            progress={}
        )

        serializer = self.get_serializer(user_quest)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """完成任务"""
        user_quest = self.get_object()

        if user_quest.status != 'active':
            return Response(
                {'detail': 'Quest is not active'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 标记为完成
        user_quest.status = 'completed'
        user_quest.completed_at = timezone.now()
        user_quest.progress_percentage = 100
        user_quest.save()

        # 发放奖励
        user_profile = request.user.profile
        user_profile.experience += user_quest.quest.xp_reward
        user_profile.coins += user_quest.quest.coins_reward
        user_profile.save()

        # 创建活动日志
        ActivityLog.objects.create(
            user=request.user,
            activity_type='quest_completed',
            details={'quest_title': user_quest.quest.title},
            xp_gained=user_quest.quest.xp_reward,
            coins_gained=user_quest.quest.coins_reward
        )

        serializer = self.get_serializer(user_quest)
        return Response(serializer.data)


# ==================== Reward & Inventory ====================

class RewardItemViewSet(viewsets.ReadOnlyModelViewSet):
    """奖励物品 ViewSet"""

    queryset = RewardItem.objects.all()
    serializer_class = RewardItemSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['item_type', 'rarity']

    def get_queryset(self):
        """过滤物品"""
        queryset = super().get_queryset()

        # 类型过滤
        item_type = self.request.query_params.get('type')
        if item_type:
            queryset = queryset.filter(item_type=item_type)

        return queryset


class UserInventoryViewSet(viewsets.ModelViewSet):
    """用户库存 ViewSet"""

    serializer_class = UserInventorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """只返回当前用户的库存"""
        return UserInventory.objects.filter(
            user=self.request.user
        ).select_related('item')

    @action(detail=True, methods=['post'])
    def equip(self, request, pk=None):
        """装备物品"""
        inventory_item = self.get_object()

        # 取消同类型的其他装备
        UserInventory.objects.filter(
            user=request.user,
            item__item_type=inventory_item.item.item_type,
            is_equipped=True
        ).update(is_equipped=False)

        # 装备当前物品
        inventory_item.is_equipped = True
        inventory_item.save()

        serializer = self.get_serializer(inventory_item)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def unequip(self, request, pk=None):
        """卸下物品"""
        inventory_item = self.get_object()

        inventory_item.is_equipped = False
        inventory_item.save()

        serializer = self.get_serializer(inventory_item)
        return Response(serializer.data)


class ActiveBoostViewSet(viewsets.ReadOnlyModelViewSet):
    """激活的增益 ViewSet"""

    serializer_class = ActiveBoostSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """只返回当前用户的有效增益"""
        return ActiveBoost.objects.filter(
            user=self.request.user,
            expires_at__gt=timezone.now()
        )


# ==================== Daily Rewards ====================

class DailyRewardViewSet(viewsets.ReadOnlyModelViewSet):
    """每日奖励 ViewSet"""

    queryset = DailyReward.objects.all()
    serializer_class = DailyRewardSerializer
    permission_classes = [AllowAny]

    @action(detail=False, methods=['post'])
    def claim(self, request):
        """领取今日奖励"""
        if not request.user.is_authenticated:
            return Response(
                {'detail': 'Authentication required'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # 获取用户今天的签到天数
        today = date.today()
        last_claim = UserDailyClaim.objects.filter(
            user=request.user
        ).order_by('-claimed_at').first()

        if last_claim:
            last_claim_date = last_claim.claimed_at.date()

            # 检查今天是否已签到
            if last_claim_date == today:
                return Response(
                    {'detail': 'Already claimed today'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 计算连续签到天数
            if last_claim_date == today - timedelta(days=1):
                day_number = last_claim.day_number + 1
            else:
                day_number = 1
        else:
            day_number = 1

        # 获取或创建奖励配置
        reward, created = DailyReward.objects.get_or_create(
            day_number=day_number,
            defaults={
                'xp_reward': day_number * 10,
                'coins_reward': day_number * 5,
                'is_milestone': day_number % 7 == 0
            }
        )

        # 创建签到记录
        claim = UserDailyClaim.objects.create(
            user=request.user,
            reward=reward,
            day_number=day_number
        )

        # 发放奖励
        user_profile = request.user.profile
        user_profile.experience += reward.xp_reward
        user_profile.coins += reward.coins_reward
        user_profile.save()

        # 创建活动日志
        ActivityLog.objects.create(
            user=request.user,
            activity_type='daily_reward',
            details={'day_number': day_number},
            xp_gained=reward.xp_reward,
            coins_gained=reward.coins_reward
        )

        serializer = UserDailyClaimSerializer(claim, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


# ==================== Streak System ====================

class StreakHistoryViewSet(viewsets.ModelViewSet):
    """打卡历史 ViewSet"""

    serializer_class = StreakHistorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['study_date']
    ordering = ['-study_date']

    def get_queryset(self):
        """只返回当前用户的打卡历史"""
        return StreakHistory.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def current_streak(self, request):
        """获取当前连续打卡天数"""
        today = date.today()
        streak_count = 0
        check_date = today

        while True:
            if StreakHistory.objects.filter(
                user=request.user,
                study_date=check_date,
                goal_achieved=True
            ).exists():
                streak_count += 1
                check_date -= timedelta(days=1)
            else:
                break

        return Response({'current_streak': streak_count})


# ==================== Skill Path System ====================

class SkillPathViewSet(viewsets.ReadOnlyModelViewSet):
    """技能路径 ViewSet"""

    queryset = SkillPath.objects.all()
    serializer_class = SkillPathSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        """过滤技能路径"""
        queryset = super().get_queryset()

        # 技能过滤
        skill = self.request.query_params.get('skill')
        if skill:
            queryset = queryset.filter(skill_name=skill)

        return queryset


class UserSkillPathViewSet(viewsets.ReadOnlyModelViewSet):
    """用户技能路径进度 ViewSet"""

    serializer_class = UserSkillPathSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """只返回当前用户的技能路径进度"""
        return UserSkillPath.objects.filter(
            user=self.request.user
        ).select_related('path')


# ==================== Store System ====================

class StoreItemViewSet(viewsets.ReadOnlyModelViewSet):
    """商店商品 ViewSet"""

    serializer_class = StoreItemSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['coins_price', 'created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        """获取可用商品"""
        queryset = StoreItem.objects.filter(is_available=True).select_related('item')

        # 过滤已过期的商品
        queryset = queryset.filter(
            Q(available_until__isnull=True) |
            Q(available_until__gt=timezone.now())
        )

        # 物品类型过滤
        item_type = self.request.query_params.get('type')
        if item_type:
            queryset = queryset.filter(item__item_type=item_type)

        return queryset

    @action(detail=False, methods=['post'])
    def purchase(self, request):
        """购买物品"""
        if not request.user.is_authenticated:
            return Response(
                {'detail': 'Authentication required'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        serializer = PurchaseItemSerializer(
            data=request.data,
            context={'request': request}
        )

        if serializer.is_valid():
            purchase = serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PurchaseHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    """购买历史 ViewSet"""

    serializer_class = PurchaseHistorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['purchased_at']
    ordering = ['-purchased_at']

    def get_queryset(self):
        """只返回当前用户的购买历史"""
        return PurchaseHistory.objects.filter(
            user=self.request.user
        ).select_related('store_item__item')


# ==================== Activity Logs ====================

class ActivityLogViewSet(viewsets.ReadOnlyModelViewSet):
    """活动日志 ViewSet"""

    serializer_class = ActivityLogSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        """只返回当前用户的活动日志"""
        return ActivityLog.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """获取活动汇总"""
        logs = self.get_queryset()

        # 总经验和金币
        total_xp = logs.aggregate(Sum('xp_gained'))['xp_gained__sum'] or 0
        total_coins = logs.aggregate(Sum('coins_gained'))['coins_gained__sum'] or 0

        # 活动类型统计
        activity_types = {}
        for log in logs[:100]:  # 最近100条
            activity_type = log.activity_type
            if activity_type not in activity_types:
                activity_types[activity_type] = 0
            activity_types[activity_type] += 1

        return Response({
            'total_xp_gained': total_xp,
            'total_coins_gained': total_coins,
            'activity_breakdown': activity_types
        })

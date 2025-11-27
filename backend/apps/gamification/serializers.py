"""Gamification serializers"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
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

User = get_user_model()


# ==================== Achievement System ====================

class AchievementCategorySerializer(serializers.ModelSerializer):
    """成就分类序列化器"""

    achievement_count = serializers.SerializerMethodField()

    class Meta:
        model = AchievementCategory
        fields = [
            'id', 'name', 'icon', 'description',
            'display_order', 'achievement_count'
        ]
        read_only_fields = ['id']

    def get_achievement_count(self, obj):
        """获取该分类下的成就数量"""
        return obj.achievements.count()


class AchievementSerializer(serializers.ModelSerializer):
    """成就序列化器"""

    category_name = serializers.CharField(source='category.name', read_only=True)
    rarity_display = serializers.CharField(source='get_rarity_display', read_only=True)
    is_earned = serializers.SerializerMethodField()

    class Meta:
        model = Achievement
        fields = [
            'id', 'category', 'category_name', 'name', 'description',
            'icon', 'badge_image_url', 'type', 'required_value',
            'unlock_criteria', 'rarity', 'rarity_display',
            'xp_reward', 'coins_reward', 'is_secret', 'is_earned',
            'display_order', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_is_earned(self, obj):
        """判断当前用户是否已获得"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.user_achievements.filter(user=request.user).exists()
        return False


class UserAchievementSerializer(serializers.ModelSerializer):
    """用户成就序列化器"""

    achievement_info = AchievementSerializer(source='achievement', read_only=True)

    class Meta:
        model = UserAchievement
        fields = ['id', 'user', 'achievement', 'achievement_info', 'earned_at']
        read_only_fields = ['id', 'user', 'earned_at']


# ==================== Quest System ====================

class QuestSerializer(serializers.ModelSerializer):
    """任务序列化器"""

    difficulty_display = serializers.CharField(source='get_difficulty_display', read_only=True)
    type_display = serializers.CharField(source='get_quest_type_display', read_only=True)
    is_active_for_user = serializers.SerializerMethodField()

    class Meta:
        model = Quest
        fields = [
            'id', 'title', 'description', 'difficulty', 'difficulty_display',
            'quest_type', 'type_display', 'objectives', 'xp_reward',
            'coins_reward', 'item_rewards', 'duration_days',
            'start_date', 'end_date', 'is_active', 'is_active_for_user',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_is_active_for_user(self, obj):
        """判断用户是否已激活该任务"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.user_quests.filter(
                user=request.user,
                status='active'
            ).exists()
        return False


class UserQuestSerializer(serializers.ModelSerializer):
    """用户任务进度序列化器"""

    quest_info = QuestSerializer(source='quest', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = UserQuest
        fields = [
            'id', 'user', 'quest', 'quest_info', 'status', 'status_display',
            'progress', 'progress_percentage', 'started_at', 'completed_at'
        ]
        read_only_fields = ['id', 'user', 'started_at']


# ==================== Reward System ====================

class RewardItemSerializer(serializers.ModelSerializer):
    """奖励物品序列化器"""

    type_display = serializers.CharField(source='get_item_type_display', read_only=True)
    is_owned = serializers.SerializerMethodField()

    class Meta:
        model = RewardItem
        fields = [
            'id', 'item_type', 'type_display', 'name', 'description',
            'image_url', 'rarity', 'coins_price', 'is_purchasable',
            'is_tradeable', 'is_owned', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_is_owned(self, obj):
        """判断用户是否拥有该物品"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.user_inventory.filter(user=request.user).exists()
        return False


class UserInventorySerializer(serializers.ModelSerializer):
    """用户库存序列化器"""

    item_info = RewardItemSerializer(source='item', read_only=True)

    class Meta:
        model = UserInventory
        fields = [
            'id', 'user', 'item', 'item_info', 'quantity',
            'is_equipped', 'acquired_at'
        ]
        read_only_fields = ['id', 'user', 'acquired_at']


class ActiveBoostSerializer(serializers.ModelSerializer):
    """激活的增益序列化器"""

    type_display = serializers.CharField(source='get_boost_type_display', read_only=True)
    is_active = serializers.SerializerMethodField()

    class Meta:
        model = ActiveBoost
        fields = [
            'id', 'user', 'boost_type', 'type_display', 'multiplier',
            'duration_minutes', 'activated_at', 'expires_at', 'is_active'
        ]
        read_only_fields = ['id', 'user', 'activated_at', 'expires_at']

    def get_is_active(self, obj):
        """判断增益是否仍然有效"""
        from django.utils import timezone
        return obj.expires_at > timezone.now()


# ==================== Daily Rewards ====================

class DailyRewardSerializer(serializers.ModelSerializer):
    """每日奖励序列化器"""

    is_claimed = serializers.SerializerMethodField()

    class Meta:
        model = DailyReward
        fields = [
            'id', 'day_number', 'xp_reward', 'coins_reward',
            'items', 'is_milestone', 'is_claimed'
        ]
        read_only_fields = ['id']

    def get_is_claimed(self, obj):
        """判断用户今天是否已领取"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            from datetime import date
            return obj.user_claims.filter(
                user=request.user,
                day_number=obj.day_number
            ).exists()
        return False


class UserDailyClaimSerializer(serializers.ModelSerializer):
    """用户每日签到序列化器"""

    reward_info = DailyRewardSerializer(source='reward', read_only=True)

    class Meta:
        model = UserDailyClaim
        fields = ['id', 'user', 'reward', 'reward_info', 'day_number', 'claimed_at']
        read_only_fields = ['id', 'user', 'claimed_at']


# ==================== Streak System ====================

class StreakHistorySerializer(serializers.ModelSerializer):
    """打卡历史序列化器"""

    class Meta:
        model = StreakHistory
        fields = [
            'id', 'user', 'study_date', 'minutes_studied',
            'activities_completed', 'goal_achieved', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']


# ==================== Skill Path System ====================

class SkillPathSerializer(serializers.ModelSerializer):
    """技能路径序列化器"""

    skill_display = serializers.CharField(source='get_skill_name_display', read_only=True)
    is_unlocked = serializers.SerializerMethodField()
    is_completed = serializers.SerializerMethodField()

    class Meta:
        model = SkillPath
        fields = [
            'id', 'skill_name', 'skill_display', 'level', 'title',
            'requirements', 'rewards', 'xp_required',
            'is_unlocked', 'is_completed'
        ]
        read_only_fields = ['id']

    def get_is_unlocked(self, obj):
        """判断用户是否已解锁"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            user_path = obj.user_progress.filter(user=request.user).first()
            return user_path.is_unlocked if user_path else False
        return False

    def get_is_completed(self, obj):
        """判断用户是否已完成"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            user_path = obj.user_progress.filter(user=request.user).first()
            return user_path.is_completed if user_path else False
        return False


class UserSkillPathSerializer(serializers.ModelSerializer):
    """用户技能路径进度序列化器"""

    path_info = SkillPathSerializer(source='path', read_only=True)

    class Meta:
        model = UserSkillPath
        fields = [
            'id', 'user', 'path', 'path_info', 'is_unlocked',
            'is_completed', 'progress_percentage',
            'unlocked_at', 'completed_at'
        ]
        read_only_fields = ['id', 'user']


# ==================== Store System ====================

class StoreItemSerializer(serializers.ModelSerializer):
    """商店商品序列化器"""

    item_info = RewardItemSerializer(source='item', read_only=True)
    final_price = serializers.SerializerMethodField()

    class Meta:
        model = StoreItem
        fields = [
            'id', 'item', 'item_info', 'coins_price', 'final_price',
            'is_available', 'stock_quantity', 'available_until',
            'discount_percentage', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_final_price(self, obj):
        """计算折扣后的价格"""
        if obj.discount_percentage > 0:
            return int(obj.coins_price * (1 - obj.discount_percentage / 100))
        return obj.coins_price


class PurchaseHistorySerializer(serializers.ModelSerializer):
    """购买历史序列化器"""

    item_name = serializers.CharField(source='store_item.item.name', read_only=True)
    item_image = serializers.CharField(source='store_item.item.image_url', read_only=True)

    class Meta:
        model = PurchaseHistory
        fields = [
            'id', 'user', 'store_item', 'item_name', 'item_image',
            'coins_spent', 'purchased_at'
        ]
        read_only_fields = ['id', 'user', 'purchased_at']


# ==================== Activity Logs ====================

class ActivityLogSerializer(serializers.ModelSerializer):
    """活动日志序列化器"""

    class Meta:
        model = ActivityLog
        fields = [
            'id', 'user', 'activity_type', 'details',
            'xp_gained', 'coins_gained', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']


# ==================== Purchase Serializer ====================

class PurchaseItemSerializer(serializers.Serializer):
    """购买物品序列化器"""

    store_item_id = serializers.UUIDField()

    def validate_store_item_id(self, value):
        """验证商品ID"""
        try:
            store_item = StoreItem.objects.get(id=value)
        except StoreItem.DoesNotExist:
            raise serializers.ValidationError("Store item not found")

        # 检查是否可用
        if not store_item.is_available:
            raise serializers.ValidationError("This item is not available")

        # 检查库存
        if store_item.stock_quantity is not None and store_item.stock_quantity <= 0:
            raise serializers.ValidationError("This item is out of stock")

        # 检查时间限制
        if store_item.available_until:
            from django.utils import timezone
            if timezone.now() > store_item.available_until:
                raise serializers.ValidationError("This item is no longer available")

        return value

    def create(self, validated_data):
        """处理购买"""
        user = self.context['request'].user
        store_item = StoreItem.objects.get(id=validated_data['store_item_id'])

        # 计算最终价格
        final_price = store_item.coins_price
        if store_item.discount_percentage > 0:
            final_price = int(final_price * (1 - store_item.discount_percentage / 100))

        # 检查用户金币是否足够
        user_profile = user.profile
        if user_profile.coins < final_price:
            raise serializers.ValidationError("Insufficient coins")

        # 扣除金币
        user_profile.coins -= final_price
        user_profile.save()

        # 添加物品到库存
        inventory_item, created = UserInventory.objects.get_or_create(
            user=user,
            item=store_item.item,
            defaults={'quantity': 1}
        )

        if not created:
            inventory_item.quantity += 1
            inventory_item.save()

        # 减少库存
        if store_item.stock_quantity is not None:
            store_item.stock_quantity -= 1
            store_item.save()

        # 创建购买记录
        purchase = PurchaseHistory.objects.create(
            user=user,
            store_item=store_item,
            coins_spent=final_price
        )

        # 创建活动日志
        ActivityLog.objects.create(
            user=user,
            activity_type='store_purchase',
            details={
                'item_name': store_item.item.name,
                'coins_spent': final_price
            },
            coins_gained=-final_price
        )

        return purchase

    def to_representation(self, instance):
        """返回购买信息"""
        return PurchaseHistorySerializer(instance).data

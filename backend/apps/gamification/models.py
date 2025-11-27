"""Gamification models"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model
from datetime import timedelta
from django.utils import timezone

User = get_user_model()


# ==================== Achievement System ====================

class AchievementCategory(models.Model):
    """成就分类模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True, verbose_name='分类名称')
    icon = models.CharField(max_length=100, blank=True, verbose_name='图标')
    description = models.TextField(blank=True, verbose_name='描述')
    display_order = models.IntegerField(default=0, verbose_name='显示顺序')

    class Meta:
        db_table = 'achievement_categories'
        verbose_name = '成就分类'
        verbose_name_plural = '成就分类'
        ordering = ['display_order', 'name']

    def __str__(self):
        return self.name


class Achievement(models.Model):
    """成就模型"""

    RARITY_CHOICES = [
        (1, 'Common'),
        (2, 'Rare'),
        (3, 'Epic'),
        (4, 'Legendary'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        AchievementCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='achievements',
        verbose_name='分类'
    )
    name = models.CharField(max_length=255, verbose_name='名称')
    description = models.TextField(blank=True, verbose_name='描述')
    icon = models.CharField(max_length=100, blank=True, verbose_name='图标')
    badge_image_url = models.CharField(max_length=500, blank=True, verbose_name='徽章图片')
    type = models.CharField(max_length=50, blank=True, verbose_name='类型')
    required_value = models.IntegerField(null=True, blank=True, verbose_name='所需值')
    unlock_criteria = models.JSONField(default=dict, blank=True, verbose_name='解锁标准')
    rarity = models.IntegerField(choices=RARITY_CHOICES, default=1, verbose_name='稀有度')
    xp_reward = models.IntegerField(default=0, verbose_name='经验奖励')
    coins_reward = models.IntegerField(default=0, verbose_name='金币奖励')
    is_secret = models.BooleanField(default=False, verbose_name='是否隐藏')
    display_order = models.IntegerField(default=0, verbose_name='显示顺序')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'achievements'
        verbose_name = '成就'
        verbose_name_plural = '成就'
        ordering = ['display_order', 'name']

    def __str__(self):
        return self.name


class UserAchievement(models.Model):
    """用户成就模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_achievements',
        verbose_name='用户'
    )
    achievement = models.ForeignKey(
        Achievement,
        on_delete=models.CASCADE,
        related_name='user_achievements',
        verbose_name='成就'
    )
    earned_at = models.DateTimeField(auto_now_add=True, verbose_name='获得时间')

    class Meta:
        db_table = 'user_achievements'
        verbose_name = '用户成就'
        verbose_name_plural = '用户成就'
        unique_together = [['user', 'achievement']]
        ordering = ['-earned_at']

    def __str__(self):
        return f"{self.user.username} - {self.achievement.name}"


# ==================== Quest System ====================

class Quest(models.Model):
    """任务模型"""

    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
        ('expert', 'Expert'),
    ]

    TYPE_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('story', 'Story'),
        ('special', 'Special'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255, verbose_name='标题')
    description = models.TextField(blank=True, verbose_name='描述')
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='medium', verbose_name='难度')
    quest_type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name='任务类型')
    objectives = models.JSONField(default=list, verbose_name='目标')
    xp_reward = models.IntegerField(default=0, verbose_name='经验奖励')
    coins_reward = models.IntegerField(default=0, verbose_name='金币奖励')
    item_rewards = models.JSONField(default=list, blank=True, verbose_name='物品奖励')
    duration_days = models.IntegerField(null=True, blank=True, verbose_name='持续天数')
    start_date = models.DateTimeField(null=True, blank=True, verbose_name='开始日期')
    end_date = models.DateTimeField(null=True, blank=True, verbose_name='结束日期')
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'quests'
        verbose_name = '任务'
        verbose_name_plural = '任务'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_quest_type_display()})"


class UserQuest(models.Model):
    """用户任务进度模型"""

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('abandoned', 'Abandoned'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_quests',
        verbose_name='用户'
    )
    quest = models.ForeignKey(
        Quest,
        on_delete=models.CASCADE,
        related_name='user_quests',
        verbose_name='任务'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name='状态')
    progress = models.JSONField(default=dict, verbose_name='进度')
    progress_percentage = models.IntegerField(default=0, verbose_name='完成百分比')
    started_at = models.DateTimeField(auto_now_add=True, verbose_name='开始时间')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='完成时间')

    class Meta:
        db_table = 'user_quests'
        verbose_name = '用户任务进度'
        verbose_name_plural = '用户任务进度'
        unique_together = [['user', 'quest']]
        indexes = [
            models.Index(fields=['user', 'status']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.quest.title} ({self.progress_percentage}%)"


# ==================== Reward System ====================

class RewardItem(models.Model):
    """奖励物品模型"""

    TYPE_CHOICES = [
        ('badge', 'Badge'),
        ('title', 'Title'),
        ('avatar', 'Avatar'),
        ('theme', 'Theme'),
        ('boost', 'Boost'),
        ('consumable', 'Consumable'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    item_type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name='物品类型')
    name = models.CharField(max_length=255, verbose_name='名称')
    description = models.TextField(blank=True, verbose_name='描述')
    image_url = models.CharField(max_length=500, blank=True, verbose_name='图片URL')
    rarity = models.IntegerField(default=1, verbose_name='稀有度')
    coins_price = models.IntegerField(null=True, blank=True, verbose_name='金币价格')
    is_purchasable = models.BooleanField(default=False, verbose_name='可购买')
    is_tradeable = models.BooleanField(default=False, verbose_name='可交易')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'reward_items'
        verbose_name = '奖励物品'
        verbose_name_plural = '奖励物品'
        ordering = ['item_type', 'name']

    def __str__(self):
        return f"{self.name} ({self.get_item_type_display()})"


class UserInventory(models.Model):
    """用户库存模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='inventory_items',
        verbose_name='用户'
    )
    item = models.ForeignKey(
        RewardItem,
        on_delete=models.CASCADE,
        related_name='user_inventory',
        verbose_name='物品'
    )
    quantity = models.IntegerField(default=1, verbose_name='数量')
    is_equipped = models.BooleanField(default=False, verbose_name='已装备')
    acquired_at = models.DateTimeField(auto_now_add=True, verbose_name='获得时间')

    class Meta:
        db_table = 'user_inventory'
        verbose_name = '用户库存'
        verbose_name_plural = '用户库存'
        indexes = [
            models.Index(fields=['user', 'is_equipped']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.item.name} x{self.quantity}"


class ActiveBoost(models.Model):
    """激活的增益模型"""

    TYPE_CHOICES = [
        ('xp_multiplier', 'XP Multiplier'),
        ('coin_multiplier', 'Coin Multiplier'),
        ('double_streak', 'Double Streak'),
        ('hint', 'Hint'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='active_boosts',
        verbose_name='用户'
    )
    boost_type = models.CharField(max_length=30, choices=TYPE_CHOICES, verbose_name='增益类型')
    multiplier = models.FloatField(default=1.5, verbose_name='倍率')
    duration_minutes = models.IntegerField(verbose_name='持续时间(分钟)')
    activated_at = models.DateTimeField(auto_now_add=True, verbose_name='激活时间')
    expires_at = models.DateTimeField(verbose_name='过期时间')

    class Meta:
        db_table = 'active_boosts'
        verbose_name = '激活的增益'
        verbose_name_plural = '激活的增益'
        indexes = [
            models.Index(fields=['user', 'expires_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.get_boost_type_display()}"

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=self.duration_minutes)
        super().save(*args, **kwargs)


# ==================== Daily Rewards ====================

class DailyReward(models.Model):
    """每日奖励模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    day_number = models.IntegerField(unique=True, verbose_name='天数')
    xp_reward = models.IntegerField(default=0, verbose_name='经验奖励')
    coins_reward = models.IntegerField(default=0, verbose_name='金币奖励')
    items = models.JSONField(default=list, blank=True, verbose_name='物品奖励')
    is_milestone = models.BooleanField(default=False, verbose_name='里程碑')

    class Meta:
        db_table = 'daily_rewards'
        verbose_name = '每日奖励'
        verbose_name_plural = '每日奖励'
        ordering = ['day_number']

    def __str__(self):
        return f"Day {self.day_number} Reward"


class UserDailyClaim(models.Model):
    """用户每日签到模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='daily_claims',
        verbose_name='用户'
    )
    reward = models.ForeignKey(
        DailyReward,
        on_delete=models.CASCADE,
        related_name='user_claims',
        verbose_name='奖励'
    )
    day_number = models.IntegerField(verbose_name='天数')
    claimed_at = models.DateTimeField(auto_now_add=True, verbose_name='领取时间')

    class Meta:
        db_table = 'user_daily_claims'
        verbose_name = '用户每日签到'
        verbose_name_plural = '用户每日签到'
        indexes = [
            models.Index(fields=['user', '-claimed_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - Day {self.day_number}"


# ==================== Streak System ====================

class StreakHistory(models.Model):
    """打卡历史模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='streak_history',
        verbose_name='用户'
    )
    study_date = models.DateField(verbose_name='学习日期')
    minutes_studied = models.IntegerField(default=0, verbose_name='学习分钟数')
    activities_completed = models.IntegerField(default=0, verbose_name='完成活动数')
    goal_achieved = models.BooleanField(default=False, verbose_name='目标达成')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'streak_history'
        verbose_name = '打卡历史'
        verbose_name_plural = '打卡历史'
        unique_together = [['user', 'study_date']]
        ordering = ['-study_date']

    def __str__(self):
        return f"{self.user.username} - {self.study_date}"


# ==================== Skill Path System ====================

class SkillPath(models.Model):
    """技能路径模型"""

    SKILL_CHOICES = [
        ('vocabulary', 'Vocabulary'),
        ('reading', 'Reading'),
        ('writing', 'Writing'),
        ('speaking', 'Speaking'),
        ('listening', 'Listening'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    skill_name = models.CharField(max_length=50, choices=SKILL_CHOICES, verbose_name='技能名称')
    level = models.IntegerField(verbose_name='等级')
    title = models.CharField(max_length=100, verbose_name='标题')
    requirements = models.JSONField(default=dict, verbose_name='前置要求')
    rewards = models.JSONField(default=dict, verbose_name='奖励')
    xp_required = models.IntegerField(default=0, verbose_name='所需经验')

    class Meta:
        db_table = 'skill_paths'
        verbose_name = '技能路径'
        verbose_name_plural = '技能路径'
        ordering = ['skill_name', 'level']

    def __str__(self):
        return f"{self.get_skill_name_display()} - Level {self.level}: {self.title}"


class UserSkillPath(models.Model):
    """用户技能路径进度模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_skill_paths',
        verbose_name='用户'
    )
    path = models.ForeignKey(
        SkillPath,
        on_delete=models.CASCADE,
        related_name='user_progress',
        verbose_name='路径'
    )
    is_unlocked = models.BooleanField(default=False, verbose_name='已解锁')
    is_completed = models.BooleanField(default=False, verbose_name='已完成')
    progress_percentage = models.IntegerField(default=0, verbose_name='完成百分比')
    unlocked_at = models.DateTimeField(null=True, blank=True, verbose_name='解锁时间')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='完成时间')

    class Meta:
        db_table = 'user_skill_paths'
        verbose_name = '用户技能路径进度'
        verbose_name_plural = '用户技能路径进度'
        unique_together = [['user', 'path']]

    def __str__(self):
        return f"{self.user.username} - {self.path.title}"


# ==================== Store System ====================

class StoreItem(models.Model):
    """商店商品模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    item = models.ForeignKey(
        RewardItem,
        on_delete=models.CASCADE,
        related_name='store_listings',
        verbose_name='物品'
    )
    coins_price = models.IntegerField(verbose_name='金币价格')
    is_available = models.BooleanField(default=True, verbose_name='可用')
    stock_quantity = models.IntegerField(null=True, blank=True, verbose_name='库存数量')
    available_until = models.DateTimeField(null=True, blank=True, verbose_name='可用截止时间')
    discount_percentage = models.IntegerField(default=0, verbose_name='折扣百分比')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'store_items'
        verbose_name = '商店商品'
        verbose_name_plural = '商店商品'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.item.name} - {self.coins_price} coins"


class PurchaseHistory(models.Model):
    """购买历史模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='purchase_history',
        verbose_name='用户'
    )
    store_item = models.ForeignKey(
        StoreItem,
        on_delete=models.CASCADE,
        related_name='purchases',
        verbose_name='商品'
    )
    coins_spent = models.IntegerField(verbose_name='花费金��')
    purchased_at = models.DateTimeField(auto_now_add=True, verbose_name='购买时间')

    class Meta:
        db_table = 'purchase_history'
        verbose_name = '购买历史'
        verbose_name_plural = '购买历史'
        ordering = ['-purchased_at']
        indexes = [
            models.Index(fields=['user']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.store_item.item.name}"


# ==================== Activity Logs ====================

class ActivityLog(models.Model):
    """活动日志模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='activity_logs',
        verbose_name='用户'
    )
    activity_type = models.CharField(max_length=100, verbose_name='活动类型')
    details = models.JSONField(default=dict, blank=True, verbose_name='详细信息')
    xp_gained = models.IntegerField(default=0, verbose_name='获得经验')
    coins_gained = models.IntegerField(default=0, verbose_name='获得金币')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'activity_logs'
        verbose_name = '活动日志'
        verbose_name_plural = '活动日志'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.activity_type}"

"""Social models"""
import uuid
import secrets
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Friendship(models.Model):
    """好友关系模型"""

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('blocked', 'Blocked'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='friendships',
        verbose_name='用户'
    )
    friend = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='friend_of',
        verbose_name='好友'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'friendships'
        verbose_name = '好友关系'
        verbose_name_plural = '好友关系'
        unique_together = [['user', 'friend']]
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['friend', 'status']),
        ]

    def __str__(self):
        return f"{self.user.username} -> {self.friend.username} ({self.status})"


class StudyGroup(models.Model):
    """学习小组模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, verbose_name='小组名称')
    description = models.TextField(blank=True, verbose_name='描述')
    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_groups',
        verbose_name='创建者'
    )
    avatar_url = models.CharField(max_length=500, blank=True, verbose_name='头像URL')
    max_members = models.IntegerField(default=50, verbose_name='最大成员数')
    is_public = models.BooleanField(default=True, verbose_name='是否公开')
    invite_code = models.CharField(max_length=20, unique=True, verbose_name='邀请码')
    tags = models.JSONField(default=list, blank=True, verbose_name='标签')
    goals = models.JSONField(default=dict, blank=True, verbose_name='目标')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'study_groups'
        verbose_name = '学习小组'
        verbose_name_plural = '学习小组'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['creator']),
            models.Index(fields=['is_public']),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.invite_code:
            self.invite_code = secrets.token_urlsafe(8)
        super().save(*args, **kwargs)


class GroupMember(models.Model):
    """小组成员模型"""

    ROLE_CHOICES = [
        ('member', 'Member'),
        ('moderator', 'Moderator'),
        ('admin', 'Admin'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    group = models.ForeignKey(
        StudyGroup,
        on_delete=models.CASCADE,
        related_name='members',
        verbose_name='小组'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='group_memberships',
        verbose_name='用户'
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member', verbose_name='角色')
    joined_at = models.DateTimeField(auto_now_add=True, verbose_name='加入时间')

    class Meta:
        db_table = 'group_members'
        verbose_name = '小组成员'
        verbose_name_plural = '小组成员'
        unique_together = [['group', 'user']]
        indexes = [
            models.Index(fields=['group']),
            models.Index(fields=['user']),
        ]

    def __str__(self):
        return f"{self.user.username} in {self.group.name}"


class GroupPost(models.Model):
    """小组帖子模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    group = models.ForeignKey(
        StudyGroup,
        on_delete=models.CASCADE,
        related_name='posts',
        verbose_name='小组'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='group_posts',
        verbose_name='用户'
    )
    content = models.TextField(verbose_name='内容')
    attachments = models.JSONField(default=list, blank=True, verbose_name='附件')
    likes_count = models.IntegerField(default=0, verbose_name='点赞数')
    comments_count = models.IntegerField(default=0, verbose_name='评论数')
    is_pinned = models.BooleanField(default=False, verbose_name='是否置顶')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'group_posts'
        verbose_name = '小组帖子'
        verbose_name_plural = '小组帖子'
        ordering = ['-is_pinned', '-created_at']
        indexes = [
            models.Index(fields=['group']),
            models.Index(fields=['group', 'is_pinned']),
        ]

    def __str__(self):
        return f"{self.user.username} in {self.group.name}: {self.content[:50]}"


class PostComment(models.Model):
    """帖子评论模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    post = models.ForeignKey(
        GroupPost,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='帖子'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='post_comments',
        verbose_name='用户'
    )
    content = models.TextField(verbose_name='评论内容')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'post_comments'
        verbose_name = '帖子评论'
        verbose_name_plural = '帖子评论'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['post']),
        ]

    def __str__(self):
        return f"{self.user.username} on post {self.post.id}"


class PostLike(models.Model):
    """帖子点赞模型"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    post = models.ForeignKey(
        GroupPost,
        on_delete=models.CASCADE,
        related_name='likes',
        verbose_name='帖子'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='post_likes',
        verbose_name='用户'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='点赞时间')

    class Meta:
        db_table = 'post_likes'
        verbose_name = '帖子点赞'
        verbose_name_plural = '帖子点赞'
        unique_together = [['post', 'user']]
        indexes = [
            models.Index(fields=['post']),
        ]

    def __str__(self):
        return f"{self.user.username} likes post {self.post.id}"


class StudySession(models.Model):
    """学习会话模型（小组学习活动）"""

    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    group = models.ForeignKey(
        StudyGroup,
        on_delete=models.CASCADE,
        related_name='study_sessions',
        verbose_name='小组'
    )
    host = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='hosted_sessions',
        verbose_name='主持人'
    )
    title = models.CharField(max_length=255, verbose_name='标题')
    description = models.TextField(blank=True, verbose_name='描述')
    scheduled_at = models.DateTimeField(verbose_name='计划时间')
    duration_minutes = models.IntegerField(default=60, verbose_name='时长(分钟)')
    meeting_link = models.CharField(max_length=500, blank=True, verbose_name='会议链接')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled', verbose_name='状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'study_sessions'
        verbose_name = '学习会话'
        verbose_name_plural = '学习会话'
        ordering = ['scheduled_at']
        indexes = [
            models.Index(fields=['group']),
            models.Index(fields=['scheduled_at', 'status']),
        ]

    def __str__(self):
        return f"{self.title} - {self.group.name}"


class SessionParticipant(models.Model):
    """会话参与者模型"""

    STATUS_CHOICES = [
        ('registered', 'Registered'),
        ('attended', 'Attended'),
        ('missed', 'Missed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(
        StudySession,
        on_delete=models.CASCADE,
        related_name='participants',
        verbose_name='会话'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='session_participations',
        verbose_name='用户'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='registered', verbose_name='状态')
    registered_at = models.DateTimeField(auto_now_add=True, verbose_name='报名时间')

    class Meta:
        db_table = 'session_participants'
        verbose_name = '会话参与者'
        verbose_name_plural = '会话参与者'
        unique_together = [['session', 'user']]
        indexes = [
            models.Index(fields=['session']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.session.title}"


class LeaderboardEntry(models.Model):
    """排行榜条目模型"""

    CATEGORY_CHOICES = [
        ('overall_xp', 'Overall XP'),
        ('vocabulary_master', 'Vocabulary Master'),
        ('reading_champion', 'Reading Champion'),
        ('writing_expert', 'Writing Expert'),
        ('speaking_star', 'Speaking Star'),
        ('listening_pro', 'Listening Pro'),
        ('weekly_champion', 'Weekly Champion'),
        ('monthly_champion', 'Monthly Champion'),
        ('streak_king', 'Streak King'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='leaderboard_entries',
        verbose_name='用户'
    )
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, verbose_name='类别')
    rank = models.IntegerField(verbose_name='排名')
    score = models.BigIntegerField(verbose_name='分数')
    period = models.CharField(max_length=50, verbose_name='周期')  # '2024-W01', '2024-01', 'all-time'
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'leaderboard_entries'
        verbose_name = '排行榜条目'
        verbose_name_plural = '排行榜条目'
        unique_together = [['user', 'category', 'period']]
        ordering = ['category', 'period', 'rank']
        indexes = [
            models.Index(fields=['category', 'period', 'rank']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.get_category_display()} #{self.rank}"


class Notification(models.Model):
    """通知模型"""

    TYPE_CHOICES = [
        ('friend_request', 'Friend Request'),
        ('friend_accepted', 'Friend Accepted'),
        ('group_invite', 'Group Invite'),
        ('group_post', 'Group Post'),
        ('session_reminder', 'Session Reminder'),
        ('achievement_unlocked', 'Achievement Unlocked'),
        ('level_up', 'Level Up'),
        ('daily_reminder', 'Daily Reminder'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='用户'
    )
    type = models.CharField(max_length=50, choices=TYPE_CHOICES, verbose_name='类型')
    title = models.CharField(max_length=255, verbose_name='标题')
    message = models.TextField(blank=True, verbose_name='消息')
    data = models.JSONField(default=dict, blank=True, verbose_name='数据')
    is_read = models.BooleanField(default=False, verbose_name='是否已读')
    action_url = models.CharField(max_length=500, blank=True, verbose_name='操作链接')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'notifications'
        verbose_name = '通知'
        verbose_name_plural = '通知'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.title}"


class ActivityFeed(models.Model):
    """活动流模型"""

    ACTIVITY_TYPE_CHOICES = [
        ('completed_vocabulary', 'Completed Vocabulary'),
        ('completed_reading', 'Completed Reading'),
        ('completed_writing', 'Completed Writing'),
        ('completed_speaking', 'Completed Speaking'),
        ('completed_listening', 'Completed Listening'),
        ('joined_group', 'Joined Group'),
        ('created_group', 'Created Group'),
        ('achievement_earned', 'Achievement Earned'),
        ('level_up', 'Level Up'),
        ('streak_milestone', 'Streak Milestone'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='activity_feeds',
        verbose_name='用户'
    )
    activity_type = models.CharField(max_length=50, choices=ACTIVITY_TYPE_CHOICES, verbose_name='活动类型')
    description = models.TextField(verbose_name='描述')
    metadata = models.JSONField(default=dict, blank=True, verbose_name='元数据')
    is_public = models.BooleanField(default=True, verbose_name='是否公开')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'activity_feed'
        verbose_name = '活动流'
        verbose_name_plural = '活动流'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['user', 'is_public']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.get_activity_type_display()}"

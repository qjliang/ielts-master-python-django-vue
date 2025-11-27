"""Social serializers"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from apps.social.models import (
    Friendship,
    StudyGroup,
    GroupMember,
    GroupPost,
    PostComment,
    PostLike,
    StudySession,
    SessionParticipant,
    LeaderboardEntry,
    Notification,
    ActivityFeed
)

User = get_user_model()


class UserBasicSerializer(serializers.ModelSerializer):
    """用户基本信息序列化器"""

    level = serializers.IntegerField(source='profile.level', read_only=True)
    avatar_url = serializers.CharField(source='profile.avatar_url', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'level', 'avatar_url']
        read_only_fields = fields


class FriendshipSerializer(serializers.ModelSerializer):
    """好友关系序列化器"""

    user_info = UserBasicSerializer(source='user', read_only=True)
    friend_info = UserBasicSerializer(source='friend', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Friendship
        fields = [
            'id', 'user', 'friend', 'user_info', 'friend_info',
            'status', 'status_display', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class FriendshipCreateSerializer(serializers.Serializer):
    """发送好友请求序列化器"""

    friend_id = serializers.UUIDField()

    def validate_friend_id(self, value):
        """验证好友ID"""
        user = self.context['request'].user

        # 不能添加自己为好友
        if str(user.id) == str(value):
            raise serializers.ValidationError("Cannot add yourself as a friend")

        # 检查用户是否存在
        try:
            User.objects.get(id=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found")

        # 检查是否已经是好友
        if Friendship.objects.filter(
            user=user,
            friend_id=value
        ).exists():
            raise serializers.ValidationError("Friendship already exists")

        return value

    def create(self, validated_data):
        """创建好友请求"""
        user = self.context['request'].user
        friend_id = validated_data['friend_id']

        friendship = Friendship.objects.create(
            user=user,
            friend_id=friend_id,
            status='pending'
        )

        # 创建通知
        Notification.objects.create(
            user_id=friend_id,
            type='friend_request',
            title='New Friend Request',
            message=f'{user.username} sent you a friend request',
            data={'friendship_id': str(friendship.id)},
            action_url=f'/friends/requests'
        )

        return friendship

    def to_representation(self, instance):
        """返回完整的好友信息"""
        return FriendshipSerializer(instance).data


class StudyGroupSerializer(serializers.ModelSerializer):
    """学习小组序列化器"""

    creator_info = UserBasicSerializer(source='creator', read_only=True)
    member_count = serializers.SerializerMethodField()
    is_member = serializers.SerializerMethodField()

    class Meta:
        model = StudyGroup
        fields = [
            'id', 'name', 'description', 'creator', 'creator_info',
            'avatar_url', 'max_members', 'is_public', 'invite_code',
            'tags', 'goals', 'member_count', 'is_member',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'creator', 'invite_code', 'created_at', 'updated_at']

    def get_member_count(self, obj):
        """获取成员数量"""
        return obj.members.count()

    def get_is_member(self, obj):
        """判断当前用户是否为成员"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.members.filter(user=request.user).exists()
        return False


class GroupMemberSerializer(serializers.ModelSerializer):
    """小组成员序列化器"""

    user_info = UserBasicSerializer(source='user', read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)

    class Meta:
        model = GroupMember
        fields = [
            'id', 'group', 'user', 'user_info',
            'role', 'role_display', 'joined_at'
        ]
        read_only_fields = ['id', 'joined_at']


class PostCommentSerializer(serializers.ModelSerializer):
    """帖子评论序列化器"""

    user_info = UserBasicSerializer(source='user', read_only=True)

    class Meta:
        model = PostComment
        fields = ['id', 'post', 'user', 'user_info', 'content', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']


class GroupPostSerializer(serializers.ModelSerializer):
    """小组帖子序列化器"""

    user_info = UserBasicSerializer(source='user', read_only=True)
    comments = PostCommentSerializer(many=True, read_only=True)
    is_liked = serializers.SerializerMethodField()

    class Meta:
        model = GroupPost
        fields = [
            'id', 'group', 'user', 'user_info', 'content', 'attachments',
            'likes_count', 'comments_count', 'is_pinned', 'is_liked',
            'comments', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'likes_count', 'comments_count', 'created_at', 'updated_at']

    def get_is_liked(self, obj):
        """判断当前用户是否已点赞"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False


class StudySessionSerializer(serializers.ModelSerializer):
    """学习会话序列化器"""

    host_info = UserBasicSerializer(source='host', read_only=True)
    group_name = serializers.CharField(source='group.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    participant_count = serializers.SerializerMethodField()
    is_registered = serializers.SerializerMethodField()

    class Meta:
        model = StudySession
        fields = [
            'id', 'group', 'group_name', 'host', 'host_info',
            'title', 'description', 'scheduled_at', 'duration_minutes',
            'meeting_link', 'status', 'status_display',
            'participant_count', 'is_registered',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'host', 'created_at', 'updated_at']

    def get_participant_count(self, obj):
        """获取参与者数量"""
        return obj.participants.count()

    def get_is_registered(self, obj):
        """判断当前用户是否已报名"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.participants.filter(user=request.user).exists()
        return False


class SessionParticipantSerializer(serializers.ModelSerializer):
    """会话参与者序列化器"""

    user_info = UserBasicSerializer(source='user', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = SessionParticipant
        fields = [
            'id', 'session', 'user', 'user_info',
            'status', 'status_display', 'registered_at'
        ]
        read_only_fields = ['id', 'user', 'registered_at']


class LeaderboardEntrySerializer(serializers.ModelSerializer):
    """排行榜条目序列化器"""

    user_info = UserBasicSerializer(source='user', read_only=True)
    category_display = serializers.CharField(source='get_category_display', read_only=True)

    class Meta:
        model = LeaderboardEntry
        fields = [
            'id', 'user', 'user_info', 'category', 'category_display',
            'rank', 'score', 'period', 'updated_at'
        ]
        read_only_fields = fields


class NotificationSerializer(serializers.ModelSerializer):
    """通知序列化器"""

    type_display = serializers.CharField(source='get_type_display', read_only=True)

    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'type', 'type_display', 'title', 'message',
            'data', 'is_read', 'action_url', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']


class ActivityFeedSerializer(serializers.ModelSerializer):
    """活动流序列化器"""

    user_info = UserBasicSerializer(source='user', read_only=True)
    activity_type_display = serializers.CharField(source='get_activity_type_display', read_only=True)

    class Meta:
        model = ActivityFeed
        fields = [
            'id', 'user', 'user_info', 'activity_type', 'activity_type_display',
            'description', 'metadata', 'is_public', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']

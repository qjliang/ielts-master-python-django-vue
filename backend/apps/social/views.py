"""Social views"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Q, Count
from django.shortcuts import get_object_or_404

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
from apps.social.serializers import (
    FriendshipSerializer,
    FriendshipCreateSerializer,
    StudyGroupSerializer,
    GroupMemberSerializer,
    GroupPostSerializer,
    PostCommentSerializer,
    StudySessionSerializer,
    SessionParticipantSerializer,
    LeaderboardEntrySerializer,
    NotificationSerializer,
    ActivityFeedSerializer
)


class FriendshipViewSet(viewsets.ModelViewSet):
    """好友关系 ViewSet"""

    serializer_class = FriendshipSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        """获取当前用户的好友关系"""
        user = self.request.user
        return Friendship.objects.filter(
            Q(user=user) | Q(friend=user)
        ).select_related('user', 'friend')

    def get_serializer_class(self):
        """根据 action 返回不同的 serializer"""
        if self.action == 'create':
            return FriendshipCreateSerializer
        return FriendshipSerializer

    @action(detail=False, methods=['get'])
    def requests(self, request):
        """获取待处理的好友请求"""
        pending_requests = Friendship.objects.filter(
            friend=request.user,
            status='pending'
        ).select_related('user', 'friend')

        serializer = self.get_serializer(pending_requests, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        """接受好友请求"""
        friendship = get_object_or_404(
            Friendship,
            id=pk,
            friend=request.user,
            status='pending'
        )

        friendship.status = 'accepted'
        friendship.save()

        # 创建双向好友关系
        Friendship.objects.get_or_create(
            user=friendship.friend,
            friend=friendship.user,
            defaults={'status': 'accepted'}
        )

        # 创建通知
        Notification.objects.create(
            user=friendship.user,
            type='friend_accepted',
            title='Friend Request Accepted',
            message=f'{request.user.username} accepted your friend request',
            action_url=f'/profile/{request.user.id}'
        )

        serializer = self.get_serializer(friendship)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """拒绝好友请求"""
        friendship = get_object_or_404(
            Friendship,
            id=pk,
            friend=request.user,
            status='pending'
        )

        friendship.delete()
        return Response({'detail': 'Friend request rejected'}, status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['post'])
    def block(self, request, pk=None):
        """拉黑好友"""
        friendship = get_object_or_404(
            Friendship,
            id=pk,
            user=request.user
        )

        friendship.status = 'blocked'
        friendship.save()

        serializer = self.get_serializer(friendship)
        return Response(serializer.data)


class StudyGroupViewSet(viewsets.ModelViewSet):
    """学习小组 ViewSet"""

    serializer_class = StudyGroupSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description', 'tags']
    ordering_fields = ['created_at', 'name']
    ordering = ['-created_at']

    def get_permissions(self):
        """公开小组允许匿名访问列表"""
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        """获取小组列表，支持过滤"""
        queryset = StudyGroup.objects.all().annotate(
            member_count=Count('members')
        )

        # 只显示公开小组或用户加入的小组
        if self.request.user.is_authenticated:
            queryset = queryset.filter(
                Q(is_public=True) | Q(members__user=self.request.user)
            ).distinct()
        else:
            queryset = queryset.filter(is_public=True)

        return queryset

    def perform_create(self, serializer):
        """创建小组并自动添加创建者为管理员"""
        group = serializer.save(creator=self.request.user)

        # 添加创建者为管理员
        GroupMember.objects.create(
            group=group,
            user=self.request.user,
            role='admin'
        )

        # 创建活动流
        ActivityFeed.objects.create(
            user=self.request.user,
            activity_type='created_group',
            description=f'Created study group "{group.name}"',
            metadata={'group_id': str(group.id)}
        )

    @action(detail=True, methods=['post'])
    def join(self, request, pk=None):
        """加入小组"""
        group = self.get_object()

        # 检查是否已经是成员
        if group.members.filter(user=request.user).exists():
            return Response(
                {'detail': 'Already a member of this group'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 检查小组是否已满
        if group.members.count() >= group.max_members:
            return Response(
                {'detail': 'Group is full'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 加入小组
        GroupMember.objects.create(
            group=group,
            user=request.user,
            role='member'
        )

        # 创建活动流
        ActivityFeed.objects.create(
            user=request.user,
            activity_type='joined_group',
            description=f'Joined study group "{group.name}"',
            metadata={'group_id': str(group.id)}
        )

        return Response({'detail': 'Successfully joined the group'})

    @action(detail=True, methods=['post'])
    def leave(self, request, pk=None):
        """离开小组"""
        group = self.get_object()

        membership = GroupMember.objects.filter(
            group=group,
            user=request.user
        ).first()

        if not membership:
            return Response(
                {'detail': 'Not a member of this group'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 创建者不能离开
        if group.creator == request.user:
            return Response(
                {'detail': 'Creator cannot leave the group'},
                status=status.HTTP_400_BAD_REQUEST
            )

        membership.delete()
        return Response({'detail': 'Successfully left the group'})

    @action(detail=True, methods=['get'])
    def members(self, request, pk=None):
        """获取小组成员列表"""
        group = self.get_object()
        members = group.members.all().select_related('user')

        serializer = GroupMemberSerializer(members, many=True, context={'request': request})
        return Response(serializer.data)


class GroupPostViewSet(viewsets.ModelViewSet):
    """小组帖子 ViewSet"""

    serializer_class = GroupPostSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'likes_count']
    ordering = ['-is_pinned', '-created_at']

    def get_queryset(self):
        """获取用户有权限查看的帖子"""
        user = self.request.user
        # 只显示用户加入的小组的帖子
        return GroupPost.objects.filter(
            group__members__user=user
        ).select_related('user', 'group').distinct()

    def perform_create(self, serializer):
        """创建帖子"""
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        """点赞帖子"""
        post = self.get_object()

        # 检查是否已点赞
        like, created = PostLike.objects.get_or_create(
            post=post,
            user=request.user
        )

        if not created:
            return Response(
                {'detail': 'Already liked this post'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 更新点赞数
        post.likes_count += 1
        post.save()

        return Response({'detail': 'Post liked successfully'})

    @action(detail=True, methods=['post'])
    def unlike(self, request, pk=None):
        """取消点赞"""
        post = self.get_object()

        like = PostLike.objects.filter(
            post=post,
            user=request.user
        ).first()

        if not like:
            return Response(
                {'detail': 'You have not liked this post'},
                status=status.HTTP_400_BAD_REQUEST
            )

        like.delete()

        # 更新点赞数
        post.likes_count = max(0, post.likes_count - 1)
        post.save()

        return Response({'detail': 'Post unliked successfully'})

    @action(detail=True, methods=['post'])
    def comment(self, request, pk=None):
        """评论帖子"""
        post = self.get_object()
        content = request.data.get('content', '').strip()

        if not content:
            return Response(
                {'detail': 'Comment content is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        comment = PostComment.objects.create(
            post=post,
            user=request.user,
            content=content
        )

        # 更新评论数
        post.comments_count += 1
        post.save()

        serializer = PostCommentSerializer(comment, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class StudySessionViewSet(viewsets.ModelViewSet):
    """学习会话 ViewSet"""

    serializer_class = StudySessionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['scheduled_at']
    ordering = ['scheduled_at']

    def get_queryset(self):
        """获取用户有权限查看的会话"""
        user = self.request.user
        # 只显示用户加入的小组的会话
        return StudySession.objects.filter(
            group__members__user=user
        ).select_related('host', 'group').distinct()

    def perform_create(self, serializer):
        """创建学习会话"""
        serializer.save(host=self.request.user)

    @action(detail=True, methods=['post'])
    def register(self, request, pk=None):
        """报名参加会话"""
        session = self.get_object()

        # 检查是否已报名
        if session.participants.filter(user=request.user).exists():
            return Response(
                {'detail': 'Already registered for this session'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 报名
        SessionParticipant.objects.create(
            session=session,
            user=request.user,
            status='registered'
        )

        # 创建通知给主持人
        if session.host != request.user:
            Notification.objects.create(
                user=session.host,
                type='session_reminder',
                title='New Session Registration',
                message=f'{request.user.username} registered for your session "{session.title}"',
                action_url=f'/sessions/{session.id}'
            )

        return Response({'detail': 'Successfully registered for the session'})

    @action(detail=True, methods=['post'])
    def unregister(self, request, pk=None):
        """取消报名"""
        session = self.get_object()

        participant = SessionParticipant.objects.filter(
            session=session,
            user=request.user
        ).first()

        if not participant:
            return Response(
                {'detail': 'Not registered for this session'},
                status=status.HTTP_400_BAD_REQUEST
            )

        participant.delete()
        return Response({'detail': 'Successfully unregistered from the session'})


class LeaderboardViewSet(viewsets.ReadOnlyModelViewSet):
    """排行榜 ViewSet（只读）"""

    serializer_class = LeaderboardEntrySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        """获取排行榜数据"""
        category = self.request.query_params.get('category', 'overall_xp')
        period = self.request.query_params.get('period', 'all-time')

        queryset = LeaderboardEntry.objects.filter(
            category=category,
            period=period
        ).select_related('user').order_by('rank')[:100]  # 只返回前100名

        return queryset


class NotificationViewSet(viewsets.ModelViewSet):
    """通知 ViewSet"""

    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        """只返回当前用户的通知"""
        return Notification.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def unread(self, request):
        """获取未读通知"""
        unread = self.get_queryset().filter(is_read=False)
        serializer = self.get_serializer(unread, many=True)
        return Response({
            'count': unread.count(),
            'notifications': serializer.data
        })

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """标记通知为已读"""
        notification = self.get_object()
        notification.is_read = True
        notification.save()

        serializer = self.get_serializer(notification)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """标记所有通知为已读"""
        self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response({'detail': 'All notifications marked as read'})


class ActivityFeedViewSet(viewsets.ReadOnlyModelViewSet):
    """活动流 ViewSet（只读）"""

    serializer_class = ActivityFeedSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        """获取活动流"""
        user = self.request.user

        # 获取用户自己的活动和好友的公开活动
        friends_ids = Friendship.objects.filter(
            user=user,
            status='accepted'
        ).values_list('friend_id', flat=True)

        queryset = ActivityFeed.objects.filter(
            Q(user=user) |
            Q(user_id__in=friends_ids, is_public=True)
        ).select_related('user')[:50]  # 只返回最近50条

        return queryset

    @action(detail=False, methods=['get'])
    def my_activities(self, request):
        """获取当前用户的活动流"""
        activities = ActivityFeed.objects.filter(
            user=request.user
        ).order_by('-created_at')[:20]

        serializer = self.get_serializer(activities, many=True)
        return Response(serializer.data)

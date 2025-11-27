"""Social URLs"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.social import views

app_name = 'social'

router = DefaultRouter()
router.register(r'friendships', views.FriendshipViewSet, basename='friendships')
router.register(r'groups', views.StudyGroupViewSet, basename='groups')
router.register(r'posts', views.GroupPostViewSet, basename='posts')
router.register(r'sessions', views.StudySessionViewSet, basename='sessions')
router.register(r'leaderboard', views.LeaderboardViewSet, basename='leaderboard')
router.register(r'notifications', views.NotificationViewSet, basename='notifications')
router.register(r'activities', views.ActivityFeedViewSet, basename='activities')

urlpatterns = [
    path('', include(router.urls)),
]

# 生成的 URL 路由:
#
# 好友系统:
# GET    /api/social/friendships/                   - 好友列表
# POST   /api/social/friendships/                   - 发送好友请求
# GET    /api/social/friendships/{id}/              - 好友关系详情
# DELETE /api/social/friendships/{id}/              - 删除好友关系
# GET    /api/social/friendships/requests/          - 待处理的好友请求
# POST   /api/social/friendships/{id}/accept/       - 接受好友请求
# POST   /api/social/friendships/{id}/reject/       - 拒绝好友请求
# POST   /api/social/friendships/{id}/block/        - 拉黑好友
#
# 学习小组:
# GET    /api/social/groups/                        - 小组列表
# POST   /api/social/groups/                        - 创建小组
# GET    /api/social/groups/{id}/                   - 小组详情
# PUT    /api/social/groups/{id}/                   - 更新小组
# DELETE /api/social/groups/{id}/                   - 删除小组
# POST   /api/social/groups/{id}/join/              - 加入小组
# POST   /api/social/groups/{id}/leave/             - 离开小组
# GET    /api/social/groups/{id}/members/           - 小组成员列表
#
# 小组帖子:
# GET    /api/social/posts/                         - 帖子列表
# POST   /api/social/posts/                         - 创建帖子
# GET    /api/social/posts/{id}/                    - 帖子详情
# PUT    /api/social/posts/{id}/                    - 更新帖子
# DELETE /api/social/posts/{id}/                    - 删除帖子
# POST   /api/social/posts/{id}/like/               - 点赞帖子
# POST   /api/social/posts/{id}/unlike/             - 取消点赞
# POST   /api/social/posts/{id}/comment/            - 评论帖子
#
# 学习会话:
# GET    /api/social/sessions/                      - 会话列表
# POST   /api/social/sessions/                      - 创建会话
# GET    /api/social/sessions/{id}/                 - 会话详情
# PUT    /api/social/sessions/{id}/                 - 更新会话
# DELETE /api/social/sessions/{id}/                 - 删除会话
# POST   /api/social/sessions/{id}/register/        - 报名参加会话
# POST   /api/social/sessions/{id}/unregister/      - 取消报名
#
# 排行榜:
# GET    /api/social/leaderboard/                   - 排行榜数据（可选参数：category, period）
# GET    /api/social/leaderboard/{id}/              - 排行榜条目详情
#
# 通知:
# GET    /api/social/notifications/                 - 通知列表
# GET    /api/social/notifications/{id}/            - 通知详情
# GET    /api/social/notifications/unread/          - 未读通知
# POST   /api/social/notifications/{id}/mark_read/  - 标记为已读
# POST   /api/social/notifications/mark_all_read/   - 标记所有为已读
#
# 活动流:
# GET    /api/social/activities/                    - 活动流（包括自己和好友的公开活动）
# GET    /api/social/activities/{id}/               - 活动详情
# GET    /api/social/activities/my_activities/      - 我的活动流

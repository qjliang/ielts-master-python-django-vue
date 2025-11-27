"""Speaking URLs"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.speaking import views

app_name = 'speaking'

router = DefaultRouter()
router.register(r'topics', views.SpeakingTopicViewSet, basename='topics')
router.register(r'practices', views.SpeakingPracticeViewSet, basename='practices')

urlpatterns = [
    path('', include(router.urls)),
]

# 生成的 URL 路由:
# GET    /api/speaking/topics/                    - 口语话题列表
# GET    /api/speaking/topics/{id}/               - 话题详情
# GET    /api/speaking/topics/random/             - 获取随机话题
# POST   /api/speaking/topics/                    - 创建话题（需管理员权限）
#
# GET    /api/speaking/practices/                 - 我的口语练习列表
# POST   /api/speaking/practices/                 - 提交口语练习
# GET    /api/speaking/practices/{id}/            - 练习详情
# GET    /api/speaking/practices/stats/           - 口语统计

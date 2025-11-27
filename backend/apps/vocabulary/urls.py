"""Vocabulary URLs"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.vocabulary import views

app_name = 'vocabulary'

router = DefaultRouter()
router.register(r'words', views.VocabularyViewSet, basename='words')
router.register(r'progress', views.UserVocabularyViewSet, basename='progress')

urlpatterns = [
    path('', include(router.urls)),
]

# 生成的 URL 路由:
# GET    /api/vocabulary/words/                    - 词汇列表（支持搜索、过滤、分页）
# GET    /api/vocabulary/words/{id}/               - 词汇详情
# POST   /api/vocabulary/words/                    - 创建词汇（需管理员权限）
# PUT    /api/vocabulary/words/{id}/               - 更新词汇（需管理员权限）
# DELETE /api/vocabulary/words/{id}/               - 删除词汇（需管理员权限）
#
# GET    /api/vocabulary/words/today_learning/     - 获取今日学习任务
# POST   /api/vocabulary/words/{id}/learn/         - 学习/复习单词
# GET    /api/vocabulary/words/stats/              - 词汇学习统计
# GET    /api/vocabulary/words/my_progress/        - 我的学习进度
#
# GET    /api/vocabulary/progress/                 - 用户词汇进度列表
# GET    /api/vocabulary/progress/{id}/            - 词汇进度详情
# PUT    /api/vocabulary/progress/{id}/            - 更新词汇进度
# PATCH  /api/vocabulary/progress/{id}/            - 部分更新词汇进度
# DELETE /api/vocabulary/progress/{id}/            - 删除词汇进度

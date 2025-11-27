"""Progress URLs"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.progress import views

app_name = 'progress'

router = DefaultRouter()
router.register(r'daily-plans', views.DailyPlanViewSet, basename='daily-plans')
router.register(r'sessions', views.LearningSessionViewSet, basename='sessions')
router.register(r'statistics', views.StudyStatisticsViewSet, basename='statistics')

urlpatterns = [
    path('', include(router.urls)),
]

# 生成的 URL 路由:
#
# ==================== Daily Plans ====================
# GET    /api/progress/daily-plans/                    - 我的每日计划列表
# POST   /api/progress/daily-plans/                    - 创建每日计划
# GET    /api/progress/daily-plans/{id}/               - 每日计划详情
# PUT    /api/progress/daily-plans/{id}/               - 更新每日计划
# DELETE /api/progress/daily-plans/{id}/               - 删除每日计划
# GET    /api/progress/daily-plans/today/              - 获取今日计划（自动创建）
# POST   /api/progress/daily-plans/{id}/update_progress/  - 更新计划进度
#
# ==================== Learning Sessions ====================
# GET    /api/progress/sessions/                       - 我的学习会话列表（可过滤：type, start_date, end_date）
# POST   /api/progress/sessions/                       - 创建学习会话
# GET    /api/progress/sessions/{id}/                  - 学习会话详情
# PUT    /api/progress/sessions/{id}/                  - 更新学习会话
# DELETE /api/progress/sessions/{id}/                  - 删除学习会话
# POST   /api/progress/sessions/start_session/         - 开始新的学习会话
# POST   /api/progress/sessions/{id}/end_session/      - 结束学习会话
# GET    /api/progress/sessions/summary/               - 学习会话汇总统计
#
# ==================== Study Statistics ====================
# GET    /api/progress/statistics/                     - 学习统计列表（可过滤：type）
# GET    /api/progress/statistics/{id}/                - 学习统计详情
# GET    /api/progress/statistics/current_week/        - 本周统计（自动创建）
# GET    /api/progress/statistics/current_month/       - 本月统计（自动创建）
# GET    /api/progress/statistics/overview/            - 总体概览（全部时间、最近7天、各模块平均分）

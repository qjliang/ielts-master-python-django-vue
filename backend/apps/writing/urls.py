"""Writing URLs"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.writing import views

app_name = 'writing'

router = DefaultRouter()
router.register(r'tasks', views.WritingTaskViewSet, basename='tasks')
router.register(r'submissions', views.WritingSubmissionViewSet, basename='submissions')

urlpatterns = [
    path('', include(router.urls)),
]

# 生成的 URL 路由:
# GET    /api/writing/tasks/                       - 写作任务列表（支持搜索、过滤、分页）
# GET    /api/writing/tasks/{id}/                  - 写作任务详情
# POST   /api/writing/tasks/                       - 创建写作任务（需管理员权限）
# PUT    /api/writing/tasks/{id}/                  - 更新写作任务（需管理员权限）
# DELETE /api/writing/tasks/{id}/                  - 删除写作任务（需管理员权限）
# GET    /api/writing/tasks/random/                - 获取随机写作任务
#
# GET    /api/writing/submissions/                 - 我的写作提交列表
# POST   /api/writing/submissions/                 - 提交写作（自动 AI 评分）
# GET    /api/writing/submissions/{id}/            - 写作提交详情
# GET    /api/writing/submissions/stats/           - 写作统计
# GET    /api/writing/submissions/{id}/feedback/   - 获取详细 AI 反馈

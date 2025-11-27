"""Reading URLs"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.reading import views

app_name = 'reading'

router = DefaultRouter()
router.register(r'passages', views.ReadingPassageViewSet, basename='passages')

urlpatterns = [
    path('', include(router.urls)),
]

# 生成的 URL 路由:
# GET    /api/reading/passages/                    - 阅读文章列表（支持搜索、过滤、分页）
# GET    /api/reading/passages/{id}/               - 阅读文章详情
# POST   /api/reading/passages/                    - 创建阅读文章（需管理员权限）
# PUT    /api/reading/passages/{id}/               - 更新阅读文章（需管理员权限）
# DELETE /api/reading/passages/{id}/               - 删除阅读文章（需管理员权限）
#
# GET    /api/reading/passages/random/             - 获取随机阅读文章
# POST   /api/reading/passages/{id}/submit_practice/ - 提交阅读练习答案
# GET    /api/reading/passages/my_practices/       - 获取我的阅���练习记录
# GET    /api/reading/passages/stats/              - 获取阅读统计

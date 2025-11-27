"""Listening URLs"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.listening import views

app_name = 'listening'

router = DefaultRouter()
router.register(r'materials', views.ListeningMaterialViewSet, basename='materials')
router.register(r'practices', views.ListeningPracticeViewSet, basename='practices')

urlpatterns = [
    path('', include(router.urls)),
]

# 生成的 URL 路由:
# GET    /api/listening/materials/                 - 听力材料列表
# GET    /api/listening/materials/{id}/            - 材料详情
# GET    /api/listening/materials/random/          - 获取随机材料
# POST   /api/listening/materials/                 - 创建材料（需管理员权限）
#
# GET    /api/listening/practices/                 - 我的听力练习列表
# POST   /api/listening/practices/                 - 提交听力练习
# GET    /api/listening/practices/{id}/            - 练习详情
# GET    /api/listening/practices/stats/           - 听力统计

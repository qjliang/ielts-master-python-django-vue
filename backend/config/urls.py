"""
URL configuration for IELTS Master project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),

    # API文档
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),

    # API endpoints
    path('api/auth/', include('apps.authentication.urls')),
    path('api/vocabulary/', include('apps.vocabulary.urls')),
    path('api/reading/', include('apps.reading.urls')),
    path('api/writing/', include('apps.writing.urls')),
    path('api/speaking/', include('apps.speaking.urls')),
    path('api/listening/', include('apps.listening.urls')),
    path('api/progress/', include('apps.progress.urls')),
    path('api/social/', include('apps.social.urls')),
    path('api/gamification/', include('apps.gamification.urls')),
]

# 开发环境下提供媒体文件服务
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

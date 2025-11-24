#!/usr/bin/env python3
"""
IELTS Master Django+Vue3 项目初始化脚本
自动生成完整的项目结构和核心代码文件
"""

import os
import sys

# 项目根目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Django应用列表
APPS = [
    'core',  # 核心功能
    'authentication',  # 认证
    'vocabulary',  # 词汇
    'reading',  # 阅读
    'writing',  # 写作
    'speaking',  # 口语
    'listening',  # 听力
    'progress',  # 进度追踪
    'social',  # 社交功能
    'gamification',  # 游戏化
]

def create_directory_structure():
    """创建目录结构"""
    print("正在创建目录结构...")

    dirs = [
        'config',
        'apps',
        'utils',
        'media/uploads',
        'media/audio',
        'media/images',
        'static/css',
        'static/js',
        'static/images',
        'logs',
    ]

    for app in APPS:
        dirs.extend([
            f'apps/{app}',
            f'apps/{app}/migrations',
            f'apps/{app}/management',
            f'apps/{app}/management/commands',
            f'apps/{app}/tests',
        ])

    for dir_path in dirs:
        full_path = os.path.join(BASE_DIR, dir_path)
        os.makedirs(full_path, exist_ok=True)
        # 创建__init__.py
        if 'apps' in dir_path or dir_path in ['config', 'utils']:
            init_file = os.path.join(full_path, '__init__.py')
            if not os.path.exists(init_file):
                open(init_file, 'w').close()

    print("✓ 目录结构创建完成")

def create_manage_py():
    """创建manage.py"""
    content = '''#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
'''
    with open(os.path.join(BASE_DIR, 'manage.py'), 'w') as f:
        f.write(content)
    os.chmod(os.path.join(BASE_DIR, 'manage.py'), 0o755)
    print("✓ manage.py 创建完成")

def create_settings():
    """创建settings.py"""
    content = '''"""
Django settings for IELTS Master project.
"""
import os
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# Build paths inside the project
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-change-this-in-production')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.getenv('DEBUG', 'True') == 'True'

ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third party
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'drf_spectacular',

    # Local apps
    'apps.core',
    'apps.authentication',
    'apps.vocabulary',
    'apps.reading',
    'apps.writing',
    'apps.speaking',
    'apps.listening',
    'apps.progress',
    'apps.social',
    'apps.gamification',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # CORS middleware
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Media files
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Custom User Model
AUTH_USER_MODEL = 'authentication.User'

# REST Framework settings
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': int(os.getenv('PAGE_SIZE', 20)),
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

# JWT Settings
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=int(os.getenv('ACCESS_TOKEN_LIFETIME_MINUTES', 60))),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=int(os.getenv('REFRESH_TOKEN_LIFETIME_DAYS', 7))),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'ALGORITHM': os.getenv('JWT_ALGORITHM', 'HS256'),
    'SIGNING_KEY': os.getenv('JWT_SECRET_KEY', SECRET_KEY),
    'AUTH_HEADER_TYPES': ('Bearer',),
}

# CORS settings
CORS_ALLOWED_ORIGINS = os.getenv(
    'CORS_ALLOWED_ORIGINS',
    'http://localhost:3000,http://localhost:5173'
).split(',')
CORS_ALLOW_CREDENTIALS = True

# Spectacular settings (API文档)
SPECTACULAR_SETTINGS = {
    'TITLE': 'IELTS Master API',
    'DESCRIPTION': '雅思学习系统 RESTful API',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
}

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'formatter': 'verbose',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
}
'''
    with open(os.path.join(BASE_DIR, 'config', 'settings.py'), 'w') as f:
        f.write(content)
    print("✓ settings.py 创建完成")

def create_urls():
    """创建urls.py"""
    content = '''"""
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
'''
    with open(os.path.join(BASE_DIR, 'config', 'urls.py'), 'w') as f:
        f.write(content)
    print("✓ urls.py 创建完成")

def create_wsgi():
    """创建wsgi.py"""
    content = '''"""
WSGI config for IELTS Master project.
"""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()
'''
    with open(os.path.join(BASE_DIR, 'config', 'wsgi.py'), 'w') as f:
        f.write(content)
    print("✓ wsgi.py 创建完成")

def create_asgi():
    """创建asgi.py"""
    content = '''"""
ASGI config for IELTS Master project.
"""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_asgi_application()
'''
    with open(os.path.join(BASE_DIR, 'config', 'asgi.py'), 'w') as f:
        f.write(content)
    print("✓ asgi.py 创建完成")

def create_app_urls():
    """为每个app创建urls.py"""
    template = '''from django.urls import path
from . import views

app_name = '{app_name}'

urlpatterns = [
    # TODO: 添加URL配置
]
'''
    for app in APPS:
        content = template.format(app_name=app)
        with open(os.path.join(BASE_DIR, 'apps', app, 'urls.py'), 'w') as f:
            f.write(content)
    print(f"✓ 创建了 {len(APPS)} 个应用的 urls.py")

def create_app_files():
    """为每个app创建基本文件"""
    files = ['models.py', 'serializers.py', 'views.py', 'admin.py', 'apps.py']

    for app in APPS:
        app_path = os.path.join(BASE_DIR, 'apps', app)

        # models.py
        with open(os.path.join(app_path, 'models.py'), 'w') as f:
            f.write(f'"""{app.title()} models"""\nfrom django.db import models\n\n# TODO: 添加模型定义\n')

        # serializers.py
        with open(os.path.join(app_path, 'serializers.py'), 'w') as f:
            f.write(f'"""{app.title()} serializers"""\nfrom rest_framework import serializers\n\n# TODO: 添加序列化器\n')

        # views.py
        with open(os.path.join(app_path, 'views.py'), 'w') as f:
            f.write(f'"""{app.title()} views"""\nfrom rest_framework import viewsets\n\n# TODO: 添加视图\n')

        # admin.py
        with open(os.path.join(app_path, 'admin.py'), 'w') as f:
            f.write(f'"""{app.title()} admin"""\nfrom django.contrib import admin\n\n# TODO: 注册模型到admin\n')

        # apps.py
        app_config_name = ''.join(word.capitalize() for word in app.split('_')) + 'Config'
        with open(os.path.join(app_path, 'apps.py'), 'w') as f:
            f.write(f"""from django.apps import AppConfig

class {app_config_name}(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.{app}'
""")

    print(f"✓ 为 {len(APPS)} 个应用创建了基本文件")

def main():
    """主函数"""
    print("=" * 60)
    print("IELTS Master Django+Vue3 项目初始化")
    print("=" * 60)
    print()

    create_directory_structure()
    create_manage_py()
    create_settings()
    create_urls()
    create_wsgi()
    create_asgi()
    create_app_urls()
    create_app_files()

    print()
    print("=" * 60)
    print("✓ 项目结构创建完成!")
    print("=" * 60)
    print()
    print("下一步操作:")
    print("1. 复制 .env.example 到 .env 并修改配置")
    print("2. 激活虚拟环境: source venv/bin/activate")
    print("3. 安装依赖: pip install -r requirements.txt")
    print("4. 运行迁移: python manage.py migrate")
    print("5. 创建超级用户: python manage.py createsuperuser")
    print("6. 启动开发服务器: python manage.py runserver")
    print()

if __name__ == '__main__':
    main()

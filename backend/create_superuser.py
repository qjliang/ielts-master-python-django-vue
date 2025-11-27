"""创建超级用户脚本"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.authentication.models import User, UserProfile, SkillProgress

# 创建超级用户
username = 'admin'
email = 'admin@ielts-master.com'
password = 'admin123456'

if not User.objects.filter(username=username).exists():
    user = User.objects.create_superuser(
        username=username,
        email=email,
        password=password,
        full_name='系统管理员',
        target_band=9.0,
        study_goal='管理IELTS Master系统'
    )

    # 创建用户资料
    UserProfile.objects.create(
        user=user,
        level=10,
        experience=5000,
        coins=1000
    )

    # 初始化技能进度
    skills = ['vocabulary', 'listening', 'speaking', 'reading', 'writing']
    for skill in skills:
        SkillProgress.objects.create(
            user=user,
            skill_name=skill,
            current_level=5,
            progress_percentage=50.0
        )

    print(f"✅ 超级用户创建成功！")
    print(f"   用户名: {username}")
    print(f"   邮箱: {email}")
    print(f"   密码: {password}")
    print(f"\n请访问 http://localhost:8000/admin/ 登录后台管理")
else:
    print(f"⚠️  用户 {username} 已存在")

from django.urls import path
from . import views

app_name = 'authentication'

urlpatterns = [
    # 用户注册
    path('register/', views.RegisterView.as_view(), name='register'),

    # 用户登录
    path('login/', views.LoginView.as_view(), name='login'),

    # 用户登出
    path('logout/', views.LogoutView.as_view(), name='logout'),

    # 获取当前用户信息
    path('me/', views.UserInfoView.as_view(), name='user-info'),

    # 更新用户基本资料
    path('profile/', views.UpdateProfileView.as_view(), name='update-profile'),

    # 更新用户游戏化资料
    path('profile/gamification/', views.UpdateUserProfileView.as_view(), name='update-user-profile'),

    # 修改密码
    path('change-password/', views.ChangePasswordView.as_view(), name='change-password'),

    # 刷新访问令牌
    path('refresh/', views.RefreshTokenView.as_view(), name='token-refresh'),
]

"""Authentication views"""
from rest_framework import status, generics, views
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model

from apps.authentication.serializers import (
    UserSerializer,
    UserRegistrationSerializer,
    UserLoginSerializer,
    ChangePasswordSerializer,
    UpdateProfileSerializer,
    UpdateUserProfileSerializer,
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """用户注册"""

    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = UserRegistrationSerializer

    def create(self, request, *args, **kwargs):
        """创建用户并返回 JWT tokens"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # 生成 JWT tokens
        refresh = RefreshToken.for_user(user)

        # 返回用户信息和 tokens
        user_serializer = UserSerializer(user)

        return Response({
            'user': user_serializer.data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            'message': '注册成功'
        }, status=status.HTTP_201_CREATED)


class LoginView(views.APIView):
    """用户登录"""

    permission_classes = [AllowAny]
    serializer_class = UserLoginSerializer

    def post(self, request):
        """验证用户并返回 JWT tokens"""
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']

        # 生成 JWT tokens
        refresh = RefreshToken.for_user(user)

        # 更新最后登录时间
        from django.utils import timezone
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])

        # 返回用户信息和 tokens
        user_serializer = UserSerializer(user)

        return Response({
            'user': user_serializer.data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            'message': '登录成功'
        }, status=status.HTTP_200_OK)


class LogoutView(views.APIView):
    """用户登出"""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        """将 refresh token 加入黑名单"""
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()

            return Response({
                'message': '登出成功'
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                'error': '登出失败',
                'detail': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


class UserInfoView(generics.RetrieveAPIView):
    """获取当前用户信息"""

    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer

    def get_object(self):
        """返回当前认证用户"""
        return self.request.user


class UpdateProfileView(generics.UpdateAPIView):
    """更新用户基本信息"""

    permission_classes = [IsAuthenticated]
    serializer_class = UpdateProfileSerializer

    def get_object(self):
        """返回当前认证用户"""
        return self.request.user

    def update(self, request, *args, **kwargs):
        """更新用户信息"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        # 返回更新后的完整用户信息
        user_serializer = UserSerializer(instance)
        return Response({
            'user': user_serializer.data,
            'message': '资料更新成功'
        })


class UpdateUserProfileView(generics.UpdateAPIView):
    """更新用户游戏化资料"""

    permission_classes = [IsAuthenticated]
    serializer_class = UpdateUserProfileSerializer

    def get_object(self):
        """返回当前用户的 profile"""
        return self.request.user.profile

    def update(self, request, *args, **kwargs):
        """更新用户资料"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({
            'profile': serializer.data,
            'message': '资料更新成功'
        })


class ChangePasswordView(views.APIView):
    """修改密码"""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        """修改用户密码"""
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({
            'message': '密码修改成功，请重新登录'
        }, status=status.HTTP_200_OK)


class RefreshTokenView(TokenObtainPairView):
    """刷新访问令牌"""

    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        """使用 refresh token 获取新的 access token"""
        response = super().post(request, *args, **kwargs)
        return Response({
            'tokens': response.data,
            'message': '令牌刷新成功'
        })


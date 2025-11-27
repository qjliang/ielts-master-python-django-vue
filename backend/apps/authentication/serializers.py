"""Authentication serializers"""
from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from apps.authentication.models import User, UserProfile, SkillProgress


class SkillProgressSerializer(serializers.ModelSerializer):
    """技能进度序列化器"""

    skill_name_display = serializers.CharField(source='get_skill_name_display', read_only=True)

    class Meta:
        model = SkillProgress
        fields = [
            'id', 'skill_name', 'skill_name_display', 'current_level',
            'progress_percentage', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserProfileSerializer(serializers.ModelSerializer):
    """用户资料序列化器"""

    theme_display = serializers.CharField(source='get_theme_display', read_only=True)
    level_progress = serializers.SerializerMethodField()
    next_level_xp = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = [
            'id', 'level', 'experience', 'coins', 'streak', 'best_streak',
            'total_study_time', 'last_study_date', 'avatar_url', 'theme',
            'theme_display', 'level_progress', 'next_level_xp',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'level', 'experience', 'coins', 'streak',
                           'best_streak', 'total_study_time', 'created_at', 'updated_at']

    def get_level_progress(self, obj):
        """获取当前等级进度百分比"""
        xp_per_level = 1000  # 每级需要1000经验
        current_level_xp = obj.experience % xp_per_level
        return round((current_level_xp / xp_per_level) * 100, 1)

    def get_next_level_xp(self, obj):
        """获取升级所需经验"""
        xp_per_level = 1000
        current_level_xp = obj.experience % xp_per_level
        return xp_per_level - current_level_xp


class UserSerializer(serializers.ModelSerializer):
    """用户信息序列化器"""

    profile = UserProfileSerializer(read_only=True)
    skill_progress = SkillProgressSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'full_name', 'target_band',
            'study_goal', 'is_active', 'last_login', 'created_at',
            'updated_at', 'profile', 'skill_progress'
        ]
        read_only_fields = ['id', 'is_active', 'last_login', 'created_at', 'updated_at']


class UserRegistrationSerializer(serializers.ModelSerializer):
    """用户注册序列化器"""

    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True, label='确认密码')

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'full_name', 'target_band', 'study_goal']
        extra_kwargs = {
            'full_name': {'required': False},
            'target_band': {'required': False},
            'study_goal': {'required': False},
        }

    def validate(self, attrs):
        """验证两次密码是否一致"""
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "密码不匹配"})
        return attrs

    def validate_email(self, value):
        """验证邮箱是否已存在"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("该邮箱已被注册")
        return value

    def validate_username(self, value):
        """验证用户名是否已存在"""
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("该用户名已被使用")
        return value

    def create(self, validated_data):
        """创建用户并初始化资料"""
        # 移除确认密码字段
        validated_data.pop('password2')

        # 创建用户
        user = User.objects.create_user(
            email=validated_data['email'],
            username=validated_data['username'],
            password=validated_data['password'],
            full_name=validated_data.get('full_name', ''),
            target_band=validated_data.get('target_band', 7.0),
            study_goal=validated_data.get('study_goal', '')
        )

        # 创建用户资料
        UserProfile.objects.create(user=user)

        # 初始化技能进度
        skills = ['vocabulary', 'listening', 'speaking', 'reading', 'writing']
        for skill in skills:
            SkillProgress.objects.create(
                user=user,
                skill_name=skill,
                current_level=1,
                progress_percentage=0.0
            )

        return user


class UserLoginSerializer(serializers.Serializer):
    """用户登录序列化器"""

    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True)

    def validate(self, attrs):
        """验证用户凭证"""
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            user = authenticate(
                request=self.context.get('request'),
                username=email,  # 使用email作为username
                password=password
            )

            if not user:
                raise serializers.ValidationError('邮箱或密码错误')

            if not user.is_active:
                raise serializers.ValidationError('该账号已被禁用')

            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('必须提供邮箱和密码')


class ChangePasswordSerializer(serializers.Serializer):
    """修改密码序列化器"""

    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True, validators=[validate_password])
    new_password2 = serializers.CharField(required=True, write_only=True, label='确认新密码')

    def validate(self, attrs):
        """验证两次新密码是否一致"""
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({"new_password": "新密码不匹配"})
        return attrs

    def validate_old_password(self, value):
        """验证旧密码是否正确"""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("旧密码错误")
        return value

    def save(self):
        """保存新密码"""
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user


class UpdateProfileSerializer(serializers.ModelSerializer):
    """更新用户资料序列化器"""

    class Meta:
        model = User
        fields = ['full_name', 'target_band', 'study_goal']

    def update(self, instance, validated_data):
        """更新用户信息"""
        instance.full_name = validated_data.get('full_name', instance.full_name)
        instance.target_band = validated_data.get('target_band', instance.target_band)
        instance.study_goal = validated_data.get('study_goal', instance.study_goal)
        instance.save()
        return instance


class UpdateUserProfileSerializer(serializers.ModelSerializer):
    """更新用户游戏化资料序列化器"""

    class Meta:
        model = UserProfile
        fields = ['avatar_url', 'theme']

    def update(self, instance, validated_data):
        """更新用户资料"""
        instance.avatar_url = validated_data.get('avatar_url', instance.avatar_url)
        instance.theme = validated_data.get('theme', instance.theme)
        instance.save()
        return instance


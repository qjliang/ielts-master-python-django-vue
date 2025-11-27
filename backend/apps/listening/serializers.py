"""Listening serializers"""
from rest_framework import serializers
from apps.listening.models import ListeningMaterial, ListeningPractice


class ListeningMaterialSerializer(serializers.ModelSerializer):
    """听力材料序列化器"""

    type_display = serializers.CharField(source='get_type_display', read_only=True)
    level_display = serializers.CharField(source='get_level_display', read_only=True)
    accent_display = serializers.CharField(source='get_accent_display', read_only=True)
    total_questions = serializers.SerializerMethodField()

    class Meta:
        model = ListeningMaterial
        fields = [
            'id', 'title', 'type', 'type_display', 'level', 'level_display',
            'duration', 'accent', 'accent_display', 'topics', 'audio_url',
            'transcript', 'questions', 'answers', 'total_questions',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_total_questions(self, obj):
        """获取总题数"""
        return len(obj.questions) if obj.questions else 0


class ListeningPracticeSerializer(serializers.ModelSerializer):
    """听力练习记录序列化器"""

    material_title = serializers.CharField(source='material.title', read_only=True)
    accuracy_percentage = serializers.SerializerMethodField()

    class Meta:
        model = ListeningPractice
        fields = [
            'id', 'user', 'material', 'material_title', 'score',
            'correct_answers', 'total_questions', 'duration',
            'user_answers', 'feedback', 'accuracy_percentage',
            'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']

    def get_accuracy_percentage(self, obj):
        """获取准确率百分比"""
        return round(obj.accuracy, 1)


class ListeningPracticeCreateSerializer(serializers.Serializer):
    """创建听力练习的序列化器"""

    material_id = serializers.UUIDField()
    user_answers = serializers.DictField()
    duration = serializers.IntegerField(min_value=0)

    def validate_material_id(self, value):
        """验证材料ID"""
        try:
            ListeningMaterial.objects.get(id=value)
        except ListeningMaterial.DoesNotExist:
            raise serializers.ValidationError("Listening material not found")
        return value

    def validate_user_answers(self, value):
        """验证用户答案"""
        if not value:
            raise serializers.ValidationError("User answers cannot be empty")
        return value

    def create(self, validated_data):
        """创建练习记录并自动评分"""
        material = ListeningMaterial.objects.get(id=validated_data['material_id'])
        user = self.context['request'].user
        user_answers = validated_data['user_answers']
        duration = validated_data['duration']

        # 计算得分
        correct_answers = 0
        total_questions = len(material.answers)

        for q_id, correct_answer in enumerate(material.answers):
            user_answer = user_answers.get(str(q_id), '')

            if isinstance(correct_answer, list):
                # 多选题
                if user_answer in correct_answer:
                    correct_answers += 1
            else:
                # 单选题或填空题（不区分大小写）
                if str(user_answer).strip().lower() == str(correct_answer).strip().lower():
                    correct_answers += 1

        # 计算分数（IELTS 0-9分制）
        accuracy = (correct_answers / total_questions * 100) if total_questions > 0 else 0

        # 准确率转换为IELTS分数
        if accuracy >= 90:
            score = 9.0
        elif accuracy >= 80:
            score = 8.0
        elif accuracy >= 70:
            score = 7.0
        elif accuracy >= 60:
            score = 6.0
        elif accuracy >= 50:
            score = 5.0
        elif accuracy >= 40:
            score = 4.0
        elif accuracy >= 30:
            score = 3.0
        elif accuracy >= 20:
            score = 2.0
        else:
            score = 1.0

        # 生成反馈
        feedback = self._generate_feedback(accuracy, material.type)

        # 创建练习记录
        practice = ListeningPractice.objects.create(
            user=user,
            material=material,
            score=score,
            correct_answers=correct_answers,
            total_questions=total_questions,
            duration=duration,
            user_answers=user_answers,
            feedback=feedback
        )

        # 更新用户经验值
        exp_gained = int(correct_answers * 5)
        user_profile = user.profile
        user_profile.experience += exp_gained
        user_profile.save()

        return practice

    def _generate_feedback(self, accuracy, material_type):
        """生成反馈"""
        feedback = {}

        if accuracy >= 90:
            feedback['overall'] = f"Excellent work on this {material_type}! Your listening comprehension is outstanding."
        elif accuracy >= 75:
            feedback['overall'] = f"Good job on this {material_type}! You understood most of the content."
        elif accuracy >= 60:
            feedback['overall'] = f"Fair performance on this {material_type}. Keep practicing to improve."
        else:
            feedback['overall'] = f"This {material_type} was challenging. Focus on improving your listening skills."

        return feedback

    def to_representation(self, instance):
        """返回完整的练习信息"""
        return ListeningPracticeSerializer(instance).data


class ListeningStatsSerializer(serializers.Serializer):
    """听力统计序列化器"""

    total_practices = serializers.IntegerField()
    average_score = serializers.FloatField()
    average_accuracy = serializers.FloatField()
    total_time_spent = serializers.IntegerField()
    best_score = serializers.FloatField()

    # 按类型统计
    by_type = serializers.DictField()

    recent_practices = ListeningPracticeSerializer(many=True)
    score_trend = serializers.ListField(child=serializers.DictField())

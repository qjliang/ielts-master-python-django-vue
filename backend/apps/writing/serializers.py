"""Writing serializers"""
from rest_framework import serializers
from apps.writing.models import WritingTask, WritingSubmission
from utils.ai_scoring import score_writing


class WritingTaskSerializer(serializers.ModelSerializer):
    """写作任务序列化器"""

    task_type_display = serializers.CharField(source='get_task_type_display', read_only=True)
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    difficulty_display = serializers.CharField(source='get_difficulty_display', read_only=True)

    class Meta:
        model = WritingTask
        fields = [
            'id', 'task_type', 'task_type_display', 'category', 'category_display',
            'difficulty', 'difficulty_display', 'prompt', 'requirements',
            'sample_answer', 'key_vocabulary', 'grammar_patterns',
            'time_limit', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class WritingSubmissionSerializer(serializers.ModelSerializer):
    """写作提交记录序列化器"""

    task_title = serializers.SerializerMethodField()
    performance_breakdown = serializers.SerializerMethodField()

    class Meta:
        model = WritingSubmission
        fields = [
            'id', 'user', 'task', 'task_title', 'task_type', 'content',
            'word_count', 'duration', 'ai_feedback', 'overall_score',
            'task_achievement_score', 'coherence_cohesion_score',
            'lexical_resource_score', 'grammar_accuracy_score',
            'suggestions', 'performance_breakdown', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']

    def get_task_title(self, obj):
        """获取任务标题"""
        return f"Task {obj.task.task_type} - {obj.task.get_category_display()}"

    def get_performance_breakdown(self, obj):
        """获取性能分析"""
        return obj.performance_breakdown


class WritingSubmissionCreateSerializer(serializers.Serializer):
    """创建写作提交的序列化器（带AI评分）"""

    task_id = serializers.UUIDField()
    content = serializers.CharField()
    duration = serializers.IntegerField(required=False, default=0)

    def validate_content(self, value):
        """验证内容"""
        if not value or not value.strip():
            raise serializers.ValidationError("Content cannot be empty")

        word_count = len(value.strip().split())
        if word_count < 50:
            raise serializers.ValidationError("Content is too short (minimum 50 words)")

        return value

    def validate_task_id(self, value):
        """验证任务ID"""
        try:
            task = WritingTask.objects.get(id=value)
        except WritingTask.DoesNotExist:
            raise serializers.ValidationError("Writing task not found")
        return value

    def create(self, validated_data):
        """创建提交并自动AI评分"""
        task = WritingTask.objects.get(id=validated_data['task_id'])
        content = validated_data['content']
        duration = validated_data.get('duration', 0)

        # 计算字数
        word_count = len(content.strip().split())

        # 使用 AI 评分引擎
        task_dict = {
            'prompt': task.prompt,
            'requirements': task.requirements,
            'key_vocabulary': task.key_vocabulary,
        }
        scoring_result = score_writing(content, task_dict, task.task_type)

        # 创建提交记录
        submission = WritingSubmission.objects.create(
            user=self.context['request'].user,
            task=task,
            task_type=task.task_type,
            content=content,
            word_count=word_count,
            duration=duration,
            ai_feedback=scoring_result['feedback'],
            overall_score=scoring_result['overall_score'],
            task_achievement_score=scoring_result['task_achievement_score'],
            coherence_cohesion_score=scoring_result['coherence_cohesion_score'],
            lexical_resource_score=scoring_result['lexical_resource_score'],
            grammar_accuracy_score=scoring_result['grammar_accuracy_score'],
            suggestions=scoring_result['suggestions']
        )

        return submission

    def to_representation(self, instance):
        """返回完整的提交信息"""
        return WritingSubmissionSerializer(instance).data


class WritingStatsSerializer(serializers.Serializer):
    """写作统计序列化器"""

    total_submissions = serializers.IntegerField()
    average_overall_score = serializers.FloatField()
    average_word_count = serializers.IntegerField()
    total_time_spent = serializers.IntegerField()  # 秒
    best_score = serializers.FloatField()

    # 四维平均分
    avg_task_achievement = serializers.FloatField()
    avg_coherence_cohesion = serializers.FloatField()
    avg_lexical_resource = serializers.FloatField()
    avg_grammar_accuracy = serializers.FloatField()

    recent_submissions = WritingSubmissionSerializer(many=True)
    score_trend = serializers.ListField(child=serializers.DictField())


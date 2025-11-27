"""Speaking serializers"""
from rest_framework import serializers
from django.db.models import Avg
from apps.speaking.models import SpeakingTopic, SpeakingPractice


class SpeakingTopicSerializer(serializers.ModelSerializer):
    """口语话题序列化器"""

    part_display = serializers.CharField(source='get_part_display', read_only=True)

    class Meta:
        model = SpeakingTopic
        fields = [
            'id', 'part', 'part_display', 'category', 'topic',
            'questions', 'sample_answers', 'vocabulary', 'grammar_points',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class SpeakingPracticeSerializer(serializers.ModelSerializer):
    """口语练习记录序列化器"""

    topic_title = serializers.CharField(source='topic.topic', read_only=True)
    topic_data = SpeakingTopicSerializer(source='topic', read_only=True)

    class Meta:
        model = SpeakingPractice
        fields = [
            'id', 'user', 'topic', 'topic_title', 'topic_data',
            'part', 'duration', 'audio_url', 'transcription',
            'fluency_score', 'lexical_score', 'grammar_score',
            'pronunciation_score', 'overall_score',
            'feedback', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']


class SpeakingPracticeCreateSerializer(serializers.Serializer):
    """创建口语练习的序列化器"""

    topic_id = serializers.UUIDField()
    duration = serializers.IntegerField(min_value=0)
    audio_url = serializers.CharField(required=False, allow_blank=True, max_length=500)
    transcription = serializers.CharField(required=False, allow_blank=True)

    # 可选的评分字段
    fluency_score = serializers.FloatField(required=False, min_value=0, max_value=9)
    lexical_score = serializers.FloatField(required=False, min_value=0, max_value=9)
    grammar_score = serializers.FloatField(required=False, min_value=0, max_value=9)
    pronunciation_score = serializers.FloatField(required=False, min_value=0, max_value=9)

    def validate_topic_id(self, value):
        """验证话题ID"""
        try:
            SpeakingTopic.objects.get(id=value)
        except SpeakingTopic.DoesNotExist:
            raise serializers.ValidationError("Speaking topic not found")
        return value

    def create(self, validated_data):
        """创建练习记录"""
        topic = SpeakingTopic.objects.get(id=validated_data['topic_id'])
        user = self.context['request'].user

        # 计算总分（如果提供了分项评分）
        scores = []
        if 'fluency_score' in validated_data:
            scores.append(validated_data['fluency_score'])
        if 'lexical_score' in validated_data:
            scores.append(validated_data['lexical_score'])
        if 'grammar_score' in validated_data:
            scores.append(validated_data['grammar_score'])
        if 'pronunciation_score' in validated_data:
            scores.append(validated_data['pronunciation_score'])

        overall_score = sum(scores) / len(scores) if scores else None

        # 创建练习记录
        practice = SpeakingPractice.objects.create(
            user=user,
            topic=topic,
            part=topic.part,
            duration=validated_data['duration'],
            audio_url=validated_data.get('audio_url', ''),
            transcription=validated_data.get('transcription', ''),
            fluency_score=validated_data.get('fluency_score'),
            lexical_score=validated_data.get('lexical_score'),
            grammar_score=validated_data.get('grammar_score'),
            pronunciation_score=validated_data.get('pronunciation_score'),
            overall_score=overall_score,
            feedback=self._generate_feedback(validated_data)
        )

        # 更新用户经验值
        exp_gained = int(overall_score * 10) if overall_score else 20
        user_profile = user.profile
        user_profile.experience += exp_gained
        user_profile.save()

        return practice

    def _generate_feedback(self, data):
        """生成反馈"""
        feedback = {}

        fluency = data.get('fluency_score')
        if fluency:
            if fluency >= 7:
                feedback['fluency'] = "Excellent fluency! Your speech flows naturally."
            elif fluency >= 5:
                feedback['fluency'] = "Good fluency with some hesitations."
            else:
                feedback['fluency'] = "Work on reducing pauses and speaking more smoothly."

        lexical = data.get('lexical_score')
        if lexical:
            if lexical >= 7:
                feedback['lexical'] = "Great vocabulary range and usage!"
            elif lexical >= 5:
                feedback['lexical'] = "Good vocabulary, try using more varied expressions."
            else:
                feedback['lexical'] = "Expand your vocabulary for better expression."

        grammar = data.get('grammar_score')
        if grammar:
            if grammar >= 7:
                feedback['grammar'] = "Excellent grammatical accuracy!"
            elif grammar >= 5:
                feedback['grammar'] = "Good grammar with minor errors."
            else:
                feedback['grammar'] = "Focus on improving grammatical structures."

        pronunciation = data.get('pronunciation_score')
        if pronunciation:
            if pronunciation >= 7:
                feedback['pronunciation'] = "Clear and accurate pronunciation!"
            elif pronunciation >= 5:
                feedback['pronunciation'] = "Generally clear with some pronunciation issues."
            else:
                feedback['pronunciation'] = "Work on pronunciation for better clarity."

        return feedback

    def to_representation(self, instance):
        """返回完整的练习信息"""
        return SpeakingPracticeSerializer(instance).data


class SpeakingStatsSerializer(serializers.Serializer):
    """口语统计序列化器"""

    total_practices = serializers.IntegerField()
    average_overall_score = serializers.FloatField()
    total_time_spent = serializers.IntegerField()
    best_score = serializers.FloatField()

    # 四维平均分
    avg_fluency = serializers.FloatField()
    avg_lexical = serializers.FloatField()
    avg_grammar = serializers.FloatField()
    avg_pronunciation = serializers.FloatField()

    # 按部分统计
    by_part = serializers.DictField()

    recent_practices = SpeakingPracticeSerializer(many=True)
    score_trend = serializers.ListField(child=serializers.DictField())

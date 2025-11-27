"""Reading serializers"""
from rest_framework import serializers
from apps.reading.models import ReadingPassage, ReadingPractice


class ReadingPassageSerializer(serializers.ModelSerializer):
    """阅读文章序列化器"""

    type_display = serializers.CharField(source='get_type_display', read_only=True)
    level_display = serializers.CharField(source='get_level_display', read_only=True)
    total_questions = serializers.SerializerMethodField()

    class Meta:
        model = ReadingPassage
        fields = [
            'id', 'title', 'type', 'type_display', 'level', 'level_display',
            'content', 'word_count', 'topics', 'questions', 'answers',
            'time_limit', 'total_questions', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_total_questions(self, obj):
        """获取总题数"""
        return len(obj.questions) if obj.questions else 0


class ReadingPracticeSerializer(serializers.ModelSerializer):
    """阅读练习记录序列化器"""

    passage_title = serializers.CharField(source='passage.title', read_only=True)
    accuracy_percentage = serializers.SerializerMethodField()

    class Meta:
        model = ReadingPractice
        fields = [
            'id', 'user', 'passage', 'passage_title', 'score', 'correct_answers',
            'total_questions', 'duration', 'user_answers', 'feedback',
            'accuracy_percentage', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']

    def get_accuracy_percentage(self, obj):
        """获取准确率百分比"""
        return round(obj.accuracy, 1)

from rest_framework import serializers

from .models import ExamAnalytics, QuestionAnalytics


class ExamAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamAnalytics
        fields = [
            "exam_id",
            "total_attempts",
            "average_score",
            "highest_score",
            "lowest_score",
            "pass_count",
            "fail_count",
            "pass_rate",
            "updated_at",
        ]


class QuestionAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionAnalytics
        fields = [
            "exam_id",
            "question_id",
            "total_responses",
            "correct_responses",
            "correct_rate",
            "difficulty_category",
            "updated_at",
        ]

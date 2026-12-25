from rest_framework import serializers

from .models import Result, QuestionGrade


class QuestionGradeSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionGrade
        fields = [
            "id",
            "exam_question_id",
            "marks_available",
            "marks_awarded",
            "is_correct",
        ]


class ResultSerializer(serializers.ModelSerializer):
    question_grades = QuestionGradeSerializer(many=True, read_only=True)

    class Meta:
        model = Result
        fields = [
            "id",
            "attempt_id",
            "exam_id",
            "student_id",
            "total_marks",
            "marks_obtained",
            "percentage",
            "pass_percentage",
            "outcome",
            "graded_at",
            "question_grades",
        ]

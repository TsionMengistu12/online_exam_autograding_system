from rest_framework import serializers

from .models import Attempt, AttemptAnswer


class AttemptAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttemptAnswer
        fields = [
            "id",
            "exam_question_id",
            "selected_option_ids",
            "saved_at",
        ]
        read_only_fields = ["id", "saved_at"]


class AttemptSerializer(serializers.ModelSerializer):
    answers = AttemptAnswerSerializer(many=True, read_only=True)

    class Meta:
        model = Attempt
        fields = [
            "id",
            "exam_id",
            "student_id",
            "attempt_number",
            "started_at",
            "expires_at",
            "submitted_at",
            "status",
            "answers",
        ]
        read_only_fields = fields

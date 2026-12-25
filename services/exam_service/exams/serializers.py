from rest_framework import serializers

from .models import Exam, ExamQuestion, ExamAssignment


class ExamQuestionStudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamQuestion
        fields = [
            "id",
            "original_question_id",
            "question_text",
            "question_type",
            "marks",
            "options_snapshot",
            "position",
        ]


class ExamQuestionInstructorSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamQuestion
        fields = [
            "id",
            "original_question_id",
            "question_text",
            "question_type",
            "marks",
            "options_snapshot",
            "answer_key_snapshot",
            "position",
        ]


class ExamSerializer(serializers.ModelSerializer):
    questions = serializers.SerializerMethodField()

    class Meta:
        model = Exam
        fields = [
            "id",
            "instructor_id",
            "title",
            "description",
            "subject",
            "duration_minutes",
            "start_time",
            "end_time",
            "total_marks",
            "pass_percentage",
            "status",
            "max_attempts",
            "created_at",
            "updated_at",
            "questions",
        ]
        read_only_fields = [
            "id",
            "instructor_id",
            "total_marks",
            "status",
            "created_at",
            "updated_at",
        ]

    def get_questions(self, obj):
        request = self.context.get("request")
        role = request.auth.get("role") if request and request.auth else None

        if role in ["INSTRUCTOR", "ADMIN"]:
            return ExamQuestionInstructorSerializer(
                obj.exam_questions.all(), many=True
            ).data

        return ExamQuestionStudentSerializer(obj.exam_questions.all(), many=True).data

    def validate(self, attrs):
        start_time = attrs.get("start_time", getattr(self.instance, "start_time", None))
        end_time = attrs.get("end_time", getattr(self.instance, "end_time", None))

        if start_time and end_time and end_time <= start_time:
            raise serializers.ValidationError(
                {"end_time": "End time must be later than start time."}
            )

        duration = attrs.get(
            "duration_minutes", getattr(self.instance, "duration_minutes", None)
        )

        if duration is not None and duration <= 0:
            raise serializers.ValidationError(
                {"duration_minutes": "Duration must be greater than zero."}
            )

        percentage = attrs.get(
            "pass_percentage", getattr(self.instance, "pass_percentage", 50)
        )

        if not 0 <= percentage <= 100:
            raise serializers.ValidationError(
                {"pass_percentage": "Must be between 0 and 100."}
            )

        return attrs


class ExamAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamAssignment
        fields = ["id", "exam", "student_id", "assigned_at"]
        read_only_fields = ["id", "assigned_at"]

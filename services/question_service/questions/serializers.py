from rest_framework import serializers
from .models import Topic, Question, Option


class TopicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Topic
        fields = "__all__"


class OptionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ["id", "option_text", "is_correct"]
        read_only_fields = ["id"]


class OptionStudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ["id", "option_text"]


class QuestionWriteSerializer(serializers.ModelSerializer):
    options = OptionWriteSerializer(many=True)

    class Meta:
        model = Question
        fields = [
            "id",
            "topic",
            "question_text",
            "question_type",
            "difficulty",
            "marks",
            "explanation",
            "is_active",
            "options",
        ]
        read_only_fields = ["id"]

    def validate(self, data):
        options = data.get("options", [])

        question_type = data.get(
            "question_type", getattr(self.instance, "question_type", None)
        )

        correct_count = sum(1 for option in options if option.get("is_correct", False))

        if question_type == "SINGLE_CHOICE" and correct_count != 1:
            raise serializers.ValidationError(
                "Single-choice questions must have exactly one correct option."
            )

        if question_type == "MULTIPLE_CHOICE" and correct_count < 1:
            raise serializers.ValidationError(
                "Multiple-choice questions need at least one correct option."
            )

        if question_type == "TRUE_FALSE" and len(options) != 2:
            raise serializers.ValidationError(
                "True/False questions must have exactly two options."
            )

        if len(options) < 2:
            raise serializers.ValidationError(
                "A question must have at least two options."
            )

        return data

    def create(self, validated_data):
        options_data = validated_data.pop("options")

        question = Question.objects.create(
            instructor_id=self.context["request"].user.id, **validated_data
        )

        for option in options_data:
            Option.objects.create(question=question, **option)

        return question

    def update(self, instance, validated_data):
        options_data = validated_data.pop("options", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        if options_data is not None:
            instance.options.all().delete()

            for option in options_data:
                Option.objects.create(question=instance, **option)

        return instance


class QuestionStudentSerializer(serializers.ModelSerializer):
    options = OptionStudentSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = [
            "id",
            "question_text",
            "question_type",
            "difficulty",
            "marks",
            "options",
        ]

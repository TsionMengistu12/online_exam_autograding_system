import uuid

from django.db import models


class ExamAnalytics(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    exam_id = models.UUIDField(unique=True, db_index=True)
    instructor_id = models.UUIDField(db_index=True)
    total_attempts = models.PositiveIntegerField(default=0)
    average_score = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    highest_score = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    lowest_score = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    pass_count = models.PositiveIntegerField(default=0)
    fail_count = models.PositiveIntegerField(default=0)
    pass_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["exam_id"]


class QuestionAnalytics(models.Model):
    class Difficulty(models.TextChoices):
        EASY = "EASY", "Easy"
        MEDIUM = "MEDIUM", "Medium"
        HARD = "HARD", "Hard"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    exam_id = models.UUIDField(db_index=True)
    question_id = models.UUIDField()
    total_responses = models.PositiveIntegerField(default=0)
    correct_responses = models.PositiveIntegerField(default=0)
    correct_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    difficulty_category = models.CharField(max_length=20, choices=Difficulty.choices)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["exam_id", "question_id"]
        constraints = [
            models.UniqueConstraint(
                fields=["exam_id", "question_id"],
                name="unique_question_analytics_per_exam",
            )
        ]


class ProcessedEvent(models.Model):
    event_id = models.UUIDField(primary_key=True)
    processed_at = models.DateTimeField(auto_now_add=True)

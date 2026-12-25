import uuid

from django.db import models


class Exam(models.Model):

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SCHEDULED = "SCHEDULED", "Scheduled"
        ACTIVE = "ACTIVE", "Active"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    instructor_id = models.UUIDField()

    title = models.CharField(max_length=255)

    description = models.TextField(blank=True)

    subject = models.CharField(max_length=150)

    duration_minutes = models.PositiveIntegerField()

    start_time = models.DateTimeField()

    end_time = models.DateTimeField()

    total_marks = models.PositiveIntegerField(default=0)

    pass_percentage = models.FloatField(default=50.0)

    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT
    )

    max_attempts = models.PositiveIntegerField(default=1)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class ExamQuestion(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    exam = models.ForeignKey(
        Exam, on_delete=models.CASCADE, related_name="exam_questions"
    )

    original_question_id = models.UUIDField()

    question_text = models.TextField()

    question_type = models.CharField(max_length=30)

    marks = models.PositiveIntegerField()

    options_snapshot = models.JSONField(default=list)

    # Private answer key. Never expose this in student serializers.
    answer_key_snapshot = models.JSONField(default=list)

    position = models.PositiveIntegerField()

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(
                fields=["exam", "original_question_id"], name="unique_question_per_exam"
            )
        ]

    def __str__(self):
        return f"{self.exam.title} - Question {self.position}"


class ExamAssignment(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="assignments")

    student_id = models.UUIDField()

    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["exam", "student_id"], name="unique_student_exam_assignment"
            )
        ]

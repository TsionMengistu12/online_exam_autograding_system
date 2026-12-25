import uuid

from django.db import models


class Attempt(models.Model):

    class Status(models.TextChoices):
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        SUBMITTED = "SUBMITTED", "Submitted"
        TIMED_OUT = "TIMED_OUT", "Timed Out"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    exam_id = models.UUIDField()

    student_id = models.UUIDField()

    attempt_number = models.PositiveIntegerField(default=1)

    started_at = models.DateTimeField()

    expires_at = models.DateTimeField()

    submitted_at = models.DateTimeField(null=True, blank=True)

    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.IN_PROGRESS
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-started_at"]
        indexes = [
            models.Index(fields=["student_id", "exam_id"]),
            models.Index(fields=["status", "expires_at"]),
        ]

    def __str__(self):
        return f"Attempt {self.attempt_number} - {self.exam_id}"


class AttemptAnswer(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    attempt = models.ForeignKey(
        Attempt, on_delete=models.CASCADE, related_name="answers"
    )

    exam_question_id = models.UUIDField()

    # Stores selected option UUIDs, not correctness information.
    selected_option_ids = models.JSONField(default=list)

    saved_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "exam_question_id"],
                name="unique_answer_per_attempt_question",
            )
        ]

    def __str__(self):
        return f"Answer for {self.exam_question_id}"

import uuid
from django.db import models


class Notification(models.Model):

    TYPE_CHOICES = [
        ("EXAM_PUBLISHED", "Exam Published"),
        ("EXAM_CANCELLED", "Exam Cancelled"),
        ("EXAM_GRADED", "Exam Graded"),
        ("EXAM_REMINDER", "Exam Reminder"),
        ("GENERAL", "General"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    event_id = models.UUIDField(null=True, blank=True)

    recipient_id = models.UUIDField(db_index=True)

    title = models.CharField(max_length=255)

    message = models.TextField()

    notification_type = models.CharField(
        max_length=30, choices=TYPE_CHOICES, default="GENERAL"
    )

    related_object_id = models.UUIDField(null=True, blank=True)

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["event_id", "recipient_id"],
                name="unique_notification_event_per_recipient",
            )
        ]

    def __str__(self):
        return f"{self.title} - {self.recipient_id}"

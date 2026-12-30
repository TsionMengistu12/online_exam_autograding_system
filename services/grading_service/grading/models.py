import uuid

from django.db import models


class Result(models.Model):

    class Outcome(models.TextChoices):
        PASS = "PASS", "Pass"
        FAIL = "FAIL", "Fail"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    attempt_id = models.UUIDField(unique=True)

    exam_id = models.UUIDField()

    instructor_id = models.UUIDField(null=True, blank=True)

    student_id = models.UUIDField()

    total_marks = models.PositiveIntegerField()

    marks_obtained = models.FloatField(default=0)

    percentage = models.FloatField(default=0)

    pass_percentage = models.FloatField()

    outcome = models.CharField(max_length=10, choices=Outcome.choices)

    graded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-graded_at"]

    def __str__(self):
        return f"Result for attempt {self.attempt_id}"


class QuestionGrade(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    result = models.ForeignKey(
        Result, on_delete=models.CASCADE, related_name="question_grades"
    )

    exam_question_id = models.UUIDField()

    marks_available = models.PositiveIntegerField()

    marks_awarded = models.FloatField(default=0)

    is_correct = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["result", "exam_question_id"],
                name="unique_question_grade_per_result",
            )
        ]

    def __str__(self):
        return f"Grade for question {self.exam_question_id}"

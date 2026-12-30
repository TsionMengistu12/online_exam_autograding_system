import uuid

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="ExamAnalytics",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("exam_id", models.UUIDField(db_index=True, unique=True)),
                ("instructor_id", models.UUIDField(db_index=True)),
                ("total_attempts", models.PositiveIntegerField(default=0)),
                ("average_score", models.DecimalField(decimal_places=2, default=0, max_digits=8)),
                ("highest_score", models.DecimalField(decimal_places=2, default=0, max_digits=8)),
                ("lowest_score", models.DecimalField(decimal_places=2, default=0, max_digits=8)),
                ("pass_count", models.PositiveIntegerField(default=0)),
                ("fail_count", models.PositiveIntegerField(default=0)),
                ("pass_rate", models.DecimalField(decimal_places=2, default=0, max_digits=5)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["exam_id"]},
        ),
        migrations.CreateModel(
            name="ProcessedEvent",
            fields=[
                ("event_id", models.UUIDField(primary_key=True, serialize=False)),
                ("processed_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name="QuestionAnalytics",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("exam_id", models.UUIDField(db_index=True)),
                ("question_id", models.UUIDField()),
                ("total_responses", models.PositiveIntegerField(default=0)),
                ("correct_responses", models.PositiveIntegerField(default=0)),
                ("correct_rate", models.DecimalField(decimal_places=2, default=0, max_digits=5)),
                ("difficulty_category", models.CharField(choices=[("EASY", "Easy"), ("MEDIUM", "Medium"), ("HARD", "Hard")], max_length=20)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["exam_id", "question_id"]},
        ),
        migrations.AddConstraint(
            model_name="questionanalytics",
            constraint=models.UniqueConstraint(
                fields=("exam_id", "question_id"),
                name="unique_question_analytics_per_exam",
            ),
        ),
    ]

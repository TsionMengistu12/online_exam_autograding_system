from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("notifications", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="notification",
            name="event_id",
            field=models.UUIDField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name="notification",
            name="notification_type",
            field=models.CharField(
                choices=[
                    ("EXAM_PUBLISHED", "Exam Published"),
                    ("EXAM_CANCELLED", "Exam Cancelled"),
                    ("EXAM_GRADED", "Exam Graded"),
                    ("EXAM_REMINDER", "Exam Reminder"),
                    ("GENERAL", "General"),
                ],
                default="GENERAL",
                max_length=30,
            ),
        ),
        migrations.AddConstraint(
            model_name="notification",
            constraint=models.UniqueConstraint(
                fields=("event_id", "recipient_id"),
                name="unique_notification_event_per_recipient",
            ),
        ),
    ]

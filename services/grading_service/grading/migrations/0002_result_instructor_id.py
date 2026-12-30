from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("grading", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="result",
            name="instructor_id",
            field=models.UUIDField(blank=True, null=True),
        ),
    ]

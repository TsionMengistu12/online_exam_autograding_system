from decimal import Decimal, ROUND_HALF_UP
import uuid

from django.db import transaction

from .models import ExamAnalytics, ProcessedEvent, QuestionAnalytics


CENT = Decimal("0.01")


def decimal_score(value):
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


@transaction.atomic
def process_result_generated(event):
    """Apply a RESULT_GENERATED event once to exam and question aggregates."""
    event_id = uuid.UUID(str(event["event_id"]))
    if event.get("event_type") != "RESULT_GENERATED":
        raise ValueError("Unsupported reporting event type.")
    data = event["data"]
    exam_id = uuid.UUID(str(data["exam_id"]))
    instructor_id = uuid.UUID(str(data["instructor_id"]))
    percentage = decimal_score(data["percentage"])
    passed = data["passed"]
    question_scores = data.get("question_scores", [])
    if not isinstance(question_scores, list):
        raise ValueError("question_scores must be a list.")

    _, created = ProcessedEvent.objects.get_or_create(event_id=event_id)
    if not created:
        return False

    analytics, _ = ExamAnalytics.objects.get_or_create(
        exam_id=exam_id,
        defaults={"instructor_id": instructor_id},
    )
    analytics = ExamAnalytics.objects.select_for_update().get(pk=analytics.pk)
    previous_count = analytics.total_attempts
    next_count = previous_count + 1
    analytics.average_score = decimal_score(
        (analytics.average_score * previous_count + percentage) / next_count
    )
    analytics.highest_score = max(analytics.highest_score, percentage)
    analytics.lowest_score = (
        percentage if previous_count == 0 else min(analytics.lowest_score, percentage)
    )
    analytics.total_attempts = next_count
    analytics.pass_count += int(bool(passed))
    analytics.fail_count += int(not bool(passed))
    analytics.pass_rate = decimal_score(analytics.pass_count * 100 / next_count)
    analytics.save()

    for score in question_scores:
        question_id = uuid.UUID(str(score["question_id"]))
        row, _ = QuestionAnalytics.objects.get_or_create(
            exam_id=exam_id,
            question_id=question_id,
            defaults={"difficulty_category": QuestionAnalytics.Difficulty.MEDIUM},
        )
        row = QuestionAnalytics.objects.select_for_update().get(pk=row.pk)
        row.total_responses += 1
        row.correct_responses += int(bool(score["is_correct"]))
        row.correct_rate = decimal_score(
            row.correct_responses * 100 / row.total_responses
        )
        if row.correct_rate <= 30:
            row.difficulty_category = QuestionAnalytics.Difficulty.HARD
        elif row.correct_rate <= 70:
            row.difficulty_category = QuestionAnalytics.Difficulty.MEDIUM
        else:
            row.difficulty_category = QuestionAnalytics.Difficulty.EASY
        row.save()

    return True

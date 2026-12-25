import requests

from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Attempt, AttemptAnswer
from .serializers import AttemptSerializer
from .permissions import IsStudent

EXAM_SERVICE_URL = "http://exam-service:8003/api/exams/"


def get_student_id(request):
    return request.user.id


def fetch_exam(exam_id, request):
    """
    Retrieve published exam information from the Exam Service.
    The student's JWT is forwarded so the Exam Service can
    enforce its own access rules.
    """
    try:
        response = requests.get(
            f"{EXAM_SERVICE_URL}{exam_id}/",
            headers={"Authorization": request.headers.get("Authorization", "")},
            timeout=10,
        )

        if response.status_code != 200:
            return None, response

        return response.json(), response

    except requests.RequestException:
        return None, None


def expire_attempt_if_needed(attempt):
    """
    Expire an attempt when its server-calculated deadline passes.
    """
    if (
        attempt.status == Attempt.Status.IN_PROGRESS
        and timezone.now() >= attempt.expires_at
    ):
        attempt.status = Attempt.Status.TIMED_OUT
        attempt.submitted_at = attempt.expires_at

        attempt.save(update_fields=["status", "submitted_at"])

    return attempt


class StartAttemptView(APIView):

    permission_classes = [IsStudent]

    def post(self, request, exam_id):

        exam, response = fetch_exam(exam_id, request)

        if exam is None:
            if response is None:
                return Response(
                    {"detail": "Exam Service is unavailable."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )

            return Response(
                {"detail": "Exam not found or unavailable."},
                status=response.status_code,
            )

        now = timezone.now()

        start_time = parse_datetime(exam["start_time"])
        end_time = parse_datetime(exam["end_time"])

        if not start_time or not end_time:
            return Response(
                {"detail": "The exam has an invalid schedule."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        if exam["status"] not in ["SCHEDULED", "ACTIVE"]:
            return Response(
                {"detail": "This exam cannot currently be started."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if now < start_time:
            return Response(
                {"detail": "This exam has not started yet."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if now >= end_time:
            return Response(
                {"detail": "The exam deadline has passed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not exam.get("questions"):
            return Response(
                {"detail": "This exam has no questions."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        student_id = get_student_id(request)

        with transaction.atomic():

            existing = Attempt.objects.filter(
                exam_id=exam_id,
                student_id=student_id,
                status=Attempt.Status.IN_PROGRESS,
            ).first()

            if existing:
                existing = expire_attempt_if_needed(existing)

                if existing.status == Attempt.Status.IN_PROGRESS:
                    return Response(
                        AttemptSerializer(existing).data, status=status.HTTP_200_OK
                    )

            previous_attempts = Attempt.objects.filter(
                exam_id=exam_id, student_id=student_id
            ).count()

            max_attempts = exam.get("max_attempts", 1)

            if previous_attempts >= max_attempts:
                return Response(
                    {"detail": "You have used all allowed attempts."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            duration = int(exam["duration_minutes"])

            expires_at = min(now + timedelta(minutes=duration), end_time)

            attempt = Attempt.objects.create(
                exam_id=exam_id,
                student_id=student_id,
                attempt_number=previous_attempts + 1,
                started_at=now,
                expires_at=expires_at,
            )

        return Response(AttemptSerializer(attempt).data, status=status.HTTP_201_CREATED)


class AttemptDetailView(APIView):

    permission_classes = [IsStudent]

    def get(self, request, attempt_id):

        try:
            attempt = Attempt.objects.get(
                id=attempt_id, student_id=get_student_id(request)
            )
        except Attempt.DoesNotExist:
            return Response(
                {"detail": "Attempt not found."}, status=status.HTTP_404_NOT_FOUND
            )

        attempt = expire_attempt_if_needed(attempt)

        exam, response = fetch_exam(attempt.exam_id, request)

        if exam is None:
            return Response(
                {"detail": "Could not retrieve exam information."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response({"attempt": AttemptSerializer(attempt).data, "exam": exam})


class SaveAnswerView(APIView):

    permission_classes = [IsStudent]

    def put(self, request, attempt_id, question_id):

        try:
            attempt = Attempt.objects.get(
                id=attempt_id, student_id=get_student_id(request)
            )
        except Attempt.DoesNotExist:
            return Response(
                {"detail": "Attempt not found."}, status=status.HTTP_404_NOT_FOUND
            )

        attempt = expire_attempt_if_needed(attempt)

        if attempt.status != Attempt.Status.IN_PROGRESS:
            return Response(
                {"detail": "This attempt is no longer accepting answers."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        selected_ids = request.data.get("selected_option_ids")

        if not isinstance(selected_ids, list):
            return Response(
                {"detail": "selected_option_ids must be a list."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(selected_ids) != len(set(selected_ids)):
            return Response(
                {"detail": "Duplicate option IDs are not allowed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        exam, response = fetch_exam(attempt.exam_id, request)

        if exam is None:
            return Response(
                {"detail": "Could not retrieve exam information."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        question = next(
            (
                item
                for item in exam.get("questions", [])
                if str(item["id"]) == str(question_id)
            ),
            None,
        )

        if question is None:
            return Response(
                {"detail": "Question does not belong to this exam."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        valid_option_ids = {
            str(option["id"]) for option in question.get("options_snapshot", [])
        }

        if not set(map(str, selected_ids)).issubset(valid_option_ids):
            return Response(
                {"detail": "One or more selected options are invalid."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if (
            question["question_type"] in ["SINGLE_CHOICE", "TRUE_FALSE"]
            and len(selected_ids) > 1
        ):
            return Response(
                {"detail": "Select only one option for this question."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            answer, created = AttemptAnswer.objects.update_or_create(
                attempt=attempt,
                exam_question_id=question_id,
                defaults={"selected_option_ids": selected_ids},
            )

        return Response(
            AttemptAnswerSerializer(answer).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class SubmitAttemptView(APIView):

    permission_classes = [IsStudent]

    def post(self, request, attempt_id):

        try:
            attempt = Attempt.objects.get(
                id=attempt_id, student_id=get_student_id(request)
            )
        except Attempt.DoesNotExist:
            return Response(
                {"detail": "Attempt not found."}, status=status.HTTP_404_NOT_FOUND
            )

        attempt = expire_attempt_if_needed(attempt)

        if attempt.status != Attempt.Status.IN_PROGRESS:
            return Response(
                {"detail": "This attempt has already ended.", "status": attempt.status},
                status=status.HTTP_400_BAD_REQUEST,
            )

        attempt.status = Attempt.Status.SUBMITTED
        attempt.submitted_at = timezone.now()

        attempt.save(update_fields=["status", "submitted_at"])

        return Response(AttemptSerializer(attempt).data, status=status.HTTP_200_OK)


class MyAttemptsView(APIView):

    permission_classes = [IsStudent]

    def get(self, request):

        attempts = Attempt.objects.filter(student_id=get_student_id(request))

        return Response(AttemptSerializer(attempts, many=True).data)

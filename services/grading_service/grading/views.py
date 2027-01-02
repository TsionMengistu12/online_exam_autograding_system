import csv
import hmac
import requests
import logging
import uuid
from django.http import HttpResponse

from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .events import publish_result_generated

from .models import Result, QuestionGrade
from .serializers import ResultSerializer

logger = logging.getLogger(__name__)


def is_internal_request(request):
    supplied_key = request.headers.get("X-Internal-Service-Key", "")
    expected_key = settings.INTERNAL_SERVICE_KEY

    return bool(expected_key) and hmac.compare_digest(supplied_key, expected_key)


def publish_result_event_safely(result_id):
    """
    Notification failures must never undo a successful grade.
    A later retry can publish the same deterministic event again.
    """
    try:
        result = Result.objects.get(id=result_id)
        instructor_id = result.instructor_id
        if not instructor_id:
            instructor_id = get_private_exam(result.exam_id).get("instructor_id")
        publish_result_generated(result, instructor_id=instructor_id)

    except Exception:
        logger.exception(
            "Could not publish RESULT_GENERATED for result %s",
            result_id,
        )


def calculate_question_grade(question, submitted_answer):
    """
    Compare selected option IDs with the private answer key.

    This MVP uses all-or-nothing grading:
    every required correct option must be selected,
    and no incorrect option may be selected.
    """
    correct_ids = {
        str(option_id) for option_id in question.get("answer_key_snapshot", [])
    }

    selected_ids = {str(option_id) for option_id in submitted_answer}

    is_correct = bool(correct_ids) and selected_ids == correct_ids

    marks = int(question["marks"])

    return {
        "is_correct": is_correct,
        "marks_awarded": float(marks if is_correct else 0),
        "marks_available": marks,
    }


def get_private_exam(exam_id):
    """
    Retrieve the private exam snapshot from the Exam Service.
    This endpoint must be protected by the internal service key.
    """
    response = requests.get(
        f"{settings.EXAM_SERVICE_URL}/api/exams/internal/exams/{exam_id}/grading/",
        headers={"X-Internal-Service-Key": settings.INTERNAL_SERVICE_KEY},
        timeout=10,
    )

    response.raise_for_status()

    return response.json()


class GradeAttemptView(APIView):
    """
    Internal endpoint called by the Attempt Service
    when a student submits an examination.
    """

    permission_classes = []

    def post(self, request):

        if not is_internal_request(request):
            return Response(
                {"detail": "Invalid internal service credentials."},
                status=status.HTTP_403_FORBIDDEN,
            )

        attempt_id = request.data.get("attempt_id")
        exam_id = request.data.get("exam_id")
        student_id = request.data.get("student_id")
        submitted_answers = request.data.get("answers", [])

        if not all([attempt_id, exam_id, student_id]):
            return Response(
                {"detail": "attempt_id, exam_id and student_id are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not isinstance(submitted_answers, list):
            return Response(
                {"detail": "answers must be a list."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        existing_result = Result.objects.filter(attempt_id=attempt_id).first()

        if existing_result:
            # Retry publishing if an earlier RabbitMQ attempt failed.
            publish_result_event_safely(existing_result.id)

            return Response(
                ResultSerializer(existing_result).data,
                status=status.HTTP_200_OK,
            )

        try:
            exam = get_private_exam(exam_id)
        except requests.RequestException:
            return Response(
                {"detail": "Could not retrieve private exam data."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        questions = exam.get("questions", [])

        if not questions:
            return Response(
                {"detail": "The exam contains no questions."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if str(exam.get("id")) != str(exam_id):
            return Response(
                {"detail": "Exam identity does not match."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        answer_map = {}

        for answer in submitted_answers:
            question_id = str(answer.get("exam_question_id", ""))

            if not question_id or question_id in answer_map:
                return Response(
                    {"detail": "Invalid or duplicate submitted answer."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            selected_ids = answer.get("selected_option_ids", [])

            if not isinstance(selected_ids, list):
                return Response(
                    {"detail": "Selected option IDs must be a list."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            answer_map[question_id] = selected_ids

        question_ids = {str(q["id"]) for q in questions}

        if not set(answer_map).issubset(question_ids):
            return Response(
                {"detail": "An answer refers to a question outside this exam."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        total_marks = sum(int(q["marks"]) for q in questions)
        marks_obtained = 0
        grade_rows = []

        for question in questions:

            question_id = str(question["id"])

            selected_ids = answer_map.get(question_id, [])

            valid_option_ids = {
                str(option["id"]) for option in question.get("options_snapshot", [])
            }

            if not set(map(str, selected_ids)).issubset(valid_option_ids):
                return Response(
                    {
                        "detail": "An answer contains an invalid option.",
                        "question_id": question_id,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            grade = calculate_question_grade(question, selected_ids)

            marks_obtained += grade["marks_awarded"]

            grade_rows.append(
                {
                    "exam_question_id": question_id,
                    **grade,
                }
            )

        percentage = (marks_obtained / total_marks) * 100 if total_marks > 0 else 0

        pass_percentage = float(exam["pass_percentage"])

        outcome = (
            Result.Outcome.PASS
            if percentage >= pass_percentage
            else Result.Outcome.FAIL
        )

        with transaction.atomic():

            result, created = Result.objects.get_or_create(
                attempt_id=attempt_id,
                defaults={
                    "exam_id": exam_id,
                    "instructor_id": exam["instructor_id"],
                    "student_id": student_id,
                    "total_marks": total_marks,
                    "marks_obtained": marks_obtained,
                    "percentage": round(percentage, 2),
                    "pass_percentage": pass_percentage,
                    "outcome": outcome,
                },
            )

            if created:
                QuestionGrade.objects.bulk_create(
                    [
                        QuestionGrade(
                            result=result,
                            exam_question_id=row["exam_question_id"],
                            marks_available=row["marks_available"],
                            marks_awarded=row["marks_awarded"],
                            is_correct=row["is_correct"],
                        )
                        for row in grade_rows
                    ]
                )

        result = Result.objects.get(id=result.id)
        publish_result_event_safely(result.id)

        return Response(
            ResultSerializer(result).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class MyResultsView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        if request.auth.get("role") != "STUDENT":
            return Response(
                {"detail": "Only students can access this endpoint."},
                status=status.HTTP_403_FORBIDDEN,
            )

        results = Result.objects.filter(student_id=request.user.id)

        return Response(ResultSerializer(results, many=True).data)


class ResultDetailView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, result_id):

        result = get_object_or_404(Result, id=result_id)

        role = request.auth.get("role")

        if role == "STUDENT" and str(result.student_id) != str(request.user.id):
            return Response(
                {"detail": "You cannot access this result."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if role not in ["STUDENT", "INSTRUCTOR", "ADMIN"]:
            return Response(
                {"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN
            )

        return Response(ResultSerializer(result).data)


class InstructorExamResultsView(APIView):
    permission_classes = [IsAuthenticated]

    def get_exam_for_request(self, request, exam_id):
        role = request.auth.get("role") if request.auth else None
        if role not in ["INSTRUCTOR", "ADMIN"]:
            return None, Response({"detail": "Only instructors and administrators can access examination results."}, status=403)
        try:
            exam = get_private_exam(exam_id)
        except requests.RequestException:
            return None, Response({"detail": "Could not verify exam access."}, status=503)
        if role == "INSTRUCTOR" and str(exam.get("instructor_id")) != str(request.user.id):
            return None, Response({"detail": "You cannot access results for this examination."}, status=403)
        return exam, None

    def get(self, request, exam_id):
        exam, error = self.get_exam_for_request(request, exam_id)
        if error:
            return error
        results = Result.objects.filter(exam_id=exam_id).prefetch_related("question_grades")
        return Response({"exam": {"id": str(exam_id), "title": exam.get("title", "")}, "results": ResultSerializer(results, many=True).data})


class InstructorExamResultsExportView(InstructorExamResultsView):
    def get(self, request, exam_id):
        exam, error = self.get_exam_for_request(request, exam_id)
        if error:
            return error
        results = Result.objects.filter(exam_id=exam_id).order_by("graded_at")
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="exam-{exam_id}-student-results.csv"'
        writer = csv.writer(response)
        writer.writerow(["exam_id", "exam_title", "student_id", "attempt_id", "total_marks", "marks_obtained", "percentage", "pass_percentage", "outcome", "graded_at"])
        for result in results:
            writer.writerow([result.exam_id, exam.get("title", ""), result.student_id, result.attempt_id, result.total_marks, result.marks_obtained, result.percentage, result.pass_percentage, result.outcome, result.graded_at.isoformat()])
        return response

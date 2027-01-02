import requests
import hmac
import json
import logging
import uuid

import pika

from django.conf import settings
from django.db import transaction
from rest_framework.permissions import AllowAny
from django.utils import timezone

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Exam, ExamQuestion, ExamAssignment
from .serializers import ExamSerializer, ExamAssignmentSerializer
from .permissions import IsInstructorOrAdmin, IsStudent

QUESTION_SERVICE_URL = settings.QUESTION_SERVICE_URL.rstrip("/") + "/api/questions/"
logger = logging.getLogger(__name__)


def publish_exam_event(exam, event_type, routing_key):
    """Publish a durable exam lifecycle event with a stable ID for retries."""
    student_ids = list(
        str(value)
        for value in ExamAssignment.objects.filter(exam=exam).values_list(
            "student_id", flat=True
        )
    )
    event_id = uuid.uuid5(uuid.NAMESPACE_URL, f"{event_type}:{exam.id}")
    event = {
        "event_id": str(event_id),
        "event_type": event_type,
        "timestamp": timezone.now().isoformat(),
        "data": {
            "exam_id": str(exam.id),
            "instructor_id": str(exam.instructor_id),
            "title": exam.title,
            "assigned_student_ids": student_ids,
        },
    }

    if settings.RABBITMQ_URL:
        parameters = pika.URLParameters(settings.RABBITMQ_URL)
        parameters.heartbeat = 600
        parameters.blocked_connection_timeout = 30
    else:
        credentials = pika.PlainCredentials(
            settings.RABBITMQ_USER, settings.RABBITMQ_PASSWORD
        )
        parameters = pika.ConnectionParameters(
            host=settings.RABBITMQ_HOST,
            credentials=credentials,
            heartbeat=600,
            blocked_connection_timeout=30,
        )

    connection = pika.BlockingConnection(parameters)

    try:
        channel = connection.channel()
        channel.exchange_declare(
            exchange=settings.RABBITMQ_EXCHANGE,
            exchange_type="topic",
            durable=True,
        )
        channel.queue_declare(
            queue=settings.RABBITMQ_NOTIFICATION_QUEUE,
            durable=True,
        )
        channel.queue_bind(
            exchange=settings.RABBITMQ_EXCHANGE,
            queue=settings.RABBITMQ_NOTIFICATION_QUEUE,
            routing_key=routing_key,
        )
        channel.basic_publish(
            exchange=settings.RABBITMQ_EXCHANGE,
            routing_key=routing_key,
            body=json.dumps(event),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
                message_id=str(event_id),
            ),
            mandatory=True,
        )
    finally:
        if connection.is_open:
            connection.close()


def get_user_id(request):
    return request.user.id


def can_manage_exam(request, exam):
    role = request.auth.get("role")

    return role == "ADMIN" or str(exam.instructor_id) == str(get_user_id(request))


class ExamListCreateView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        role = request.auth.get("role")

        if role in ["INSTRUCTOR", "ADMIN"]:
            exams = Exam.objects.all()

            if role == "INSTRUCTOR":
                exams = exams.filter(instructor_id=get_user_id(request))
        else:
            assigned_exam_ids = ExamAssignment.objects.filter(
                student_id=get_user_id(request)
            ).values_list("exam_id", flat=True)
            exams = Exam.objects.filter(
                id__in=assigned_exam_ids,
                status__in=["SCHEDULED", "ACTIVE", "COMPLETED"],
            )

        serializer = ExamSerializer(exams, many=True, context={"request": request})

        return Response(serializer.data)

    def post(self, request):
        if request.auth.get("role") not in ["INSTRUCTOR", "ADMIN"]:
            return Response(
                {"detail": "Only instructors and administrators can create exams."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = ExamSerializer(data=request.data)

        if serializer.is_valid():
            exam = serializer.save(instructor_id=get_user_id(request))

            return Response(
                ExamSerializer(exam, context={"request": request}).data,
                status=status.HTTP_201_CREATED,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ExamDetailView(APIView):

    permission_classes = [IsAuthenticated]

    def get_object(self, exam_id):
        try:
            return Exam.objects.get(id=exam_id)
        except Exam.DoesNotExist:
            return None

    def get(self, request, exam_id):
        exam = self.get_object(exam_id)

        if not exam:
            return Response(
                {"detail": "Exam not found."}, status=status.HTTP_404_NOT_FOUND
            )

        role = request.auth.get("role")

        if role in ["INSTRUCTOR", "ADMIN"]:
            if not can_manage_exam(request, exam):
                return Response(
                    {"detail": "You cannot access this exam."},
                    status=status.HTTP_403_FORBIDDEN,
                )
        elif exam.status not in ["SCHEDULED", "ACTIVE", "COMPLETED"]:
            return Response(
                {"detail": "This exam is not available."},
                status=status.HTTP_403_FORBIDDEN,
            )
        elif not ExamAssignment.objects.filter(
            exam=exam, student_id=get_user_id(request)
        ).exists():
            return Response(
                {"detail": "This exam is not assigned to you."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = ExamSerializer(exam, context={"request": request})

        return Response(serializer.data)

    def put(self, request, exam_id):
        exam = self.get_object(exam_id)

        if not exam:
            return Response(
                {"detail": "Exam not found."}, status=status.HTTP_404_NOT_FOUND
            )

        if not can_manage_exam(request, exam):
            return Response(
                {"detail": "You cannot edit this exam."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if exam.status != "DRAFT":
            return Response(
                {"detail": "Only draft exams can be edited."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = ExamSerializer(exam, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()

            return Response(ExamSerializer(exam, context={"request": request}).data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AddExamQuestionsView(APIView):

    permission_classes = [IsInstructorOrAdmin]

    def post(self, request, exam_id):
        try:
            exam = Exam.objects.get(id=exam_id)
        except Exam.DoesNotExist:
            return Response(
                {"detail": "Exam not found."}, status=status.HTTP_404_NOT_FOUND
            )

        if not can_manage_exam(request, exam):
            return Response(
                {"detail": "You cannot modify this exam."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if exam.status != "DRAFT":
            return Response(
                {"detail": "Questions can only be added to draft exams."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        question_ids = request.data.get("question_ids")

        if not isinstance(question_ids, list) or not question_ids:
            return Response(
                {"detail": "Provide a non-empty question_ids list."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(question_ids) != len(set(question_ids)):
            return Response(
                {"detail": "Duplicate question IDs are not allowed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        headers = {"Authorization": request.headers.get("Authorization", "")}

        new_questions = []

        # Fetch and validate every question before saving any snapshots.
        for question_id in question_ids:
            try:
                response = requests.get(
                    f"{QUESTION_SERVICE_URL}{question_id}/", headers=headers, timeout=10
                )
            except requests.RequestException:
                return Response(
                    {"detail": "Could not connect to Question Service."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )

            if response.status_code != 200:
                return Response(
                    {
                        "detail": "A question could not be retrieved.",
                        "question_id": question_id,
                        "question_service_status": response.status_code,
                        "question_service_response": response.text[:500],
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            question = response.json()
            options = question.get("options", [])

            if not isinstance(options, list) or not options:
                return Response(
                    {
                        "detail": "A selected question has no options.",
                        "question_id": question_id,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            correct_option_ids = [
                option["id"] for option in options if option.get("is_correct") is True
            ]

            if not correct_option_ids:
                return Response(
                    {
                        "detail": "A selected question has no correct answer.",
                        "question_id": question_id,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            new_questions.append(
                {
                    "id": question["id"],
                    "question_text": question["question_text"],
                    "question_type": question["question_type"],
                    "marks": question["marks"],
                    "options": options,
                    "answer_key": correct_option_ids,
                }
            )

        existing_ids = set(
            str(value)
            for value in ExamQuestion.objects.filter(exam=exam).values_list(
                "original_question_id", flat=True
            )
        )

        if any(q["id"] in existing_ids for q in new_questions):
            return Response(
                {"detail": "One or more questions are already in this exam."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        current_position = exam.exam_questions.count()

        for index, question in enumerate(new_questions, start=1):
            options_snapshot = [
                {
                    "id": option["id"],
                    "option_text": option["option_text"],
                }
                for option in question["options"]
            ]

            ExamQuestion.objects.create(
                exam=exam,
                original_question_id=question["id"],
                question_text=question["question_text"],
                question_type=question["question_type"],
                marks=question["marks"],
                options_snapshot=options_snapshot,
                answer_key_snapshot=question["answer_key"],
                position=current_position + index,
            )

        exam.total_marks = sum(item["marks"] for item in new_questions) + sum(
            item.marks
            for item in exam.exam_questions.exclude(
                original_question_id__in=[item["id"] for item in new_questions]
            )
        )

        exam.save(update_fields=["total_marks", "updated_at"])

        return Response(
            ExamSerializer(exam, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )


class PublishExamView(APIView):

    permission_classes = [IsInstructorOrAdmin]

    def post(self, request, exam_id):
        try:
            exam = Exam.objects.get(id=exam_id)
        except Exam.DoesNotExist:
            return Response(
                {"detail": "Exam not found."}, status=status.HTTP_404_NOT_FOUND
            )

        if not can_manage_exam(request, exam):
            return Response(
                {"detail": "You cannot publish this exam."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if exam.status in [Exam.Status.SCHEDULED, Exam.Status.ACTIVE]:
            try:
                publish_exam_event(exam, "EXAM_PUBLISHED", "exam.published")
            except Exception:
                logger.exception(
                    "Could not republish EXAM_PUBLISHED for exam %s", exam.id
                )
                return Response(
                    {
                        "detail": "Exam is published, but its notification event could not be sent."
                    },
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )
            return Response(ExamSerializer(exam, context={"request": request}).data)

        if exam.status != Exam.Status.DRAFT:
            return Response(
                {"detail": "Only draft exams can be published."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not exam.exam_questions.exists():
            return Response(
                {"detail": "Add at least one question before publishing."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not exam.assignments.exists():
            return Response(
                {
                    "detail": "Assign the exam to at least one student before publishing."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if exam.end_time <= timezone.now():
            return Response(
                {"detail": "The exam end time must be in the future."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        exam.status = "ACTIVE" if exam.start_time <= timezone.now() else "SCHEDULED"
        exam.save(update_fields=["status", "updated_at"])

        try:
            publish_exam_event(exam, "EXAM_PUBLISHED", "exam.published")
        except Exception:
            logger.exception("Could not publish EXAM_PUBLISHED for exam %s", exam.id)
            return Response(
                {
                    "detail": "Exam was published, but its notification event could not be sent. Retry this endpoint to publish the event.",
                    "exam": ExamSerializer(exam, context={"request": request}).data,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(ExamSerializer(exam, context={"request": request}).data)


class CancelExamView(APIView):
    permission_classes = [IsInstructorOrAdmin]

    def post(self, request, exam_id):
        try:
            exam = Exam.objects.get(id=exam_id)
        except Exam.DoesNotExist:
            return Response(
                {"detail": "Exam not found."}, status=status.HTTP_404_NOT_FOUND
            )

        if not can_manage_exam(request, exam):
            return Response(
                {"detail": "You cannot cancel this exam."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if exam.status == Exam.Status.CANCELLED:
            try:
                publish_exam_event(exam, "EXAM_CANCELLED", "exam.cancelled")
            except Exception:
                logger.exception(
                    "Could not republish EXAM_CANCELLED for exam %s", exam.id
                )
                return Response(
                    {
                        "detail": "Exam is cancelled, but its notification event could not be sent."
                    },
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )
            return Response(ExamSerializer(exam, context={"request": request}).data)
        if exam.status not in [Exam.Status.SCHEDULED, Exam.Status.ACTIVE]:
            return Response(
                {"detail": "Only scheduled or active exams can be cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        exam.status = Exam.Status.CANCELLED
        exam.save(update_fields=["status", "updated_at"])
        try:
            publish_exam_event(exam, "EXAM_CANCELLED", "exam.cancelled")
        except Exception:
            logger.exception("Could not publish EXAM_CANCELLED for exam %s", exam.id)
            return Response(
                {
                    "detail": "Exam was cancelled, but its notification event could not be sent. Retry this endpoint to publish the event."
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response(ExamSerializer(exam, context={"request": request}).data)


class ExamAssignmentsView(APIView):
    permission_classes = [IsInstructorOrAdmin]

    def get(self, request, exam_id):
        try:
            exam = Exam.objects.get(id=exam_id)
        except Exam.DoesNotExist:
            return Response(
                {"detail": "Exam not found."}, status=status.HTTP_404_NOT_FOUND
            )
        if not can_manage_exam(request, exam):
            return Response(
                {"detail": "You cannot view these assignments."},
                status=status.HTTP_403_FORBIDDEN,
            )
        assignments = ExamAssignment.objects.filter(exam=exam)
        return Response(ExamAssignmentSerializer(assignments, many=True).data)

    def post(self, request, exam_id):
        try:
            exam = Exam.objects.get(id=exam_id)
        except Exam.DoesNotExist:
            return Response(
                {"detail": "Exam not found."}, status=status.HTTP_404_NOT_FOUND
            )
        if not can_manage_exam(request, exam):
            return Response(
                {"detail": "You cannot assign this exam."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if exam.status != Exam.Status.DRAFT:
            return Response(
                {
                    "detail": "Assignments can only be changed while the exam is a draft."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        student_ids = request.data.get("student_ids")
        if not isinstance(student_ids, list):
            return Response(
                {"student_ids": "Provide a list of student UUIDs."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            normalized_ids = [uuid.UUID(str(value)) for value in student_ids]
        except (ValueError, TypeError, AttributeError):
            return Response(
                {"student_ids": "Every student ID must be a valid UUID."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if len(set(normalized_ids)) != len(normalized_ids):
            return Response(
                {"student_ids": "Duplicate student IDs are not allowed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            validation_response = requests.post(
                f"{settings.AUTH_SERVICE_URL}/api/auth/internal/students/validate/",
                headers={"X-Internal-Service-Key": settings.INTERNAL_SERVICE_KEY},
                json={"student_ids": [str(value) for value in normalized_ids]},
                timeout=10,
            )
            validation_response.raise_for_status()
            valid_ids = {
                uuid.UUID(value) for value in validation_response.json()["student_ids"]
            }
        except (requests.RequestException, KeyError, TypeError, ValueError):
            logger.exception("Could not validate student IDs with Auth Service")
            return Response(
                {"detail": "Could not validate students with Auth Service."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        if valid_ids != set(normalized_ids):
            return Response(
                {
                    "student_ids": "One or more IDs do not belong to active student accounts."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            current_ids = set(
                ExamAssignment.objects.filter(exam=exam).values_list(
                    "student_id", flat=True
                )
            )
            incoming_ids = set(normalized_ids)
            ExamAssignment.objects.filter(exam=exam).exclude(
                student_id__in=incoming_ids
            ).delete()
            ExamAssignment.objects.bulk_create(
                [
                    ExamAssignment(exam=exam, student_id=value)
                    for value in incoming_ids - current_ids
                ]
            )
        assignments = ExamAssignment.objects.filter(exam=exam)
        return Response(ExamAssignmentSerializer(assignments, many=True).data)


class AvailableExamsView(APIView):

    permission_classes = [IsStudent]

    def get(self, request):
        now = timezone.now()
        assigned_exam_ids = ExamAssignment.objects.filter(
            student_id=get_user_id(request)
        ).values_list("exam_id", flat=True)

        exams = Exam.objects.filter(
            id__in=assigned_exam_ids,
            status__in=["SCHEDULED", "ACTIVE"],
            start_time__lte=now,
            end_time__gt=now,
        )

        serializer = ExamSerializer(exams, many=True, context={"request": request})

        return Response(serializer.data)


class UpcomingExamsView(APIView):

    permission_classes = [IsStudent]

    def get(self, request):
        assigned_exam_ids = ExamAssignment.objects.filter(
            student_id=get_user_id(request)
        ).values_list("exam_id", flat=True)
        exams = Exam.objects.filter(
            id__in=assigned_exam_ids,
            status="SCHEDULED",
            start_time__gt=timezone.now(),
        )

        serializer = ExamSerializer(exams, many=True, context={"request": request})

        return Response(serializer.data)


class InternalExamGradingView(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, exam_id):

        supplied_key = request.headers.get("X-Internal-Service-Key", "")

        expected_key = settings.INTERNAL_SERVICE_KEY

        if not expected_key or not hmac.compare_digest(supplied_key, expected_key):
            return Response(
                {"detail": "Invalid internal service credentials."},
                status=status.HTTP_403_FORBIDDEN,
            )

        try:
            exam = Exam.objects.get(id=exam_id)
        except Exam.DoesNotExist:
            return Response(
                {"detail": "Exam not found."}, status=status.HTTP_404_NOT_FOUND
            )

        # The Exam Service keeps future exams in SCHEDULED and does not run a
        # background status transition. The Attempt Service validates the
        # scheduled start/end window before a student can start; the internal
        # service-key check protects this snapshot endpoint.
        if exam.status not in ["SCHEDULED", "ACTIVE", "COMPLETED"]:
            return Response(
                {"detail": "This exam is not available for grading."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        student_id = request.query_params.get("student_id")
        if student_id:
            try:
                normalized_student_id = uuid.UUID(student_id)
            except (ValueError, TypeError, AttributeError):
                return Response(
                    {"detail": "Invalid student_id."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if not ExamAssignment.objects.filter(
                exam=exam, student_id=normalized_student_id
            ).exists():
                return Response(
                    {"detail": "This exam is not assigned to this student."},
                    status=status.HTTP_403_FORBIDDEN,
                )

        questions = ExamQuestion.objects.filter(exam=exam)

        return Response(
            {
                "id": str(exam.id),
                "instructor_id": str(exam.instructor_id),
                "title": exam.title,
                "status": exam.status,
                "start_time": exam.start_time,
                "end_time": exam.end_time,
                "duration_minutes": exam.duration_minutes,
                "max_attempts": exam.max_attempts,
                "total_marks": exam.total_marks,
                "pass_percentage": exam.pass_percentage,
                "questions": [
                    {
                        "id": str(question.id),
                        "question_text": question.question_text,
                        "question_type": question.question_type,
                        "marks": question.marks,
                        "options_snapshot": question.options_snapshot,
                        "answer_key_snapshot": question.answer_key_snapshot,
                        "position": question.position,
                    }
                    for question in questions
                ],
            }
        )

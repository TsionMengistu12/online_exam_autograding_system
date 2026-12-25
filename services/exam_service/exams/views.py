import requests
import hmac

from django.conf import settings
from rest_framework.permissions import AllowAny
from django.utils import timezone

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Exam, ExamQuestion
from .serializers import ExamSerializer
from .permissions import IsInstructorOrAdmin, IsStudent

QUESTION_SERVICE_URL = "http://question-service:8002/api/questions/"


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
            exams = Exam.objects.filter(status__in=["SCHEDULED", "ACTIVE", "COMPLETED"])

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

        if exam.status != "DRAFT":
            return Response(
                {"detail": "Only draft exams can be published."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not exam.exam_questions.exists():
            return Response(
                {"detail": "Add at least one question before publishing."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if exam.end_time <= timezone.now():
            return Response(
                {"detail": "The exam end time must be in the future."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        exam.status = "ACTIVE" if exam.start_time <= timezone.now() else "SCHEDULED"

        exam.save(update_fields=["status", "updated_at"])

        return Response(ExamSerializer(exam, context={"request": request}).data)


class AvailableExamsView(APIView):

    permission_classes = [IsStudent]

    def get(self, request):
        now = timezone.now()

        exams = Exam.objects.filter(
            status__in=["SCHEDULED", "ACTIVE"], start_time__lte=now, end_time__gt=now
        )

        serializer = ExamSerializer(exams, many=True, context={"request": request})

        return Response(serializer.data)


class UpcomingExamsView(APIView):

    permission_classes = [IsStudent]

    def get(self, request):
        exams = Exam.objects.filter(status="SCHEDULED", start_time__gt=timezone.now())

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

        if exam.status not in ["ACTIVE", "COMPLETED"]:
            return Response(
                {"detail": "This exam is not available for grading."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        questions = ExamQuestion.objects.filter(exam=exam)

        return Response(
            {
                "id": str(exam.id),
                "title": exam.title,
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

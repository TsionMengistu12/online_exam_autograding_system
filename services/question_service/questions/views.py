from django.db import transaction
from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied

from .models import Topic, Question
from .serializers import (
    TopicSerializer,
    QuestionWriteSerializer,
    QuestionStudentSerializer,
)
from .permissions import IsInstructorOrAdmin


class TopicListCreateView(generics.ListCreateAPIView):
    queryset = Topic.objects.all()
    serializer_class = TopicSerializer
    permission_classes = [IsInstructorOrAdmin]


class QuestionListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Question.objects.filter(is_active=True).prefetch_related("options")

        role = self.request.auth.get("role")

        if role == "ADMIN":
            return Question.objects.all().prefetch_related("options")

        if role == "INSTRUCTOR":
            return Question.objects.filter(
                instructor_id=self.request.user.id
            ).prefetch_related("options")

        return queryset

    def get_serializer_class(self):
        if self.request.auth.get("role") in ["INSTRUCTOR", "ADMIN"]:
            return QuestionWriteSerializer

        return QuestionStudentSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsInstructorOrAdmin()]

        return [permissions.IsAuthenticated()]


class QuestionDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Question.objects.all()

    def get_permissions(self):
        if self.request.method in ["PUT", "PATCH", "DELETE"]:
            return [IsInstructorOrAdmin()]

        return [permissions.IsAuthenticated()]

    def get_serializer_class(self):
        if self.request.auth.get("role") in ["INSTRUCTOR", "ADMIN"]:
            return QuestionWriteSerializer

        return QuestionStudentSerializer

    def get_object(self):
        question = super().get_object()
        role = self.request.auth.get("role")

        if role == "INSTRUCTOR" and str(question.instructor_id) != str(
            self.request.user.id
        ):
            raise PermissionDenied("You cannot access another instructor's question.")

        return question

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=["is_active"])

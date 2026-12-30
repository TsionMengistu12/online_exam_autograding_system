from django.contrib.auth import get_user_model
import hmac
import uuid

from django.conf import settings
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import RegisterSerializer, UserSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class IsAdminRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == User.Role.ADMIN
        )


class UserListView(generics.ListAPIView):
    queryset = User.objects.all().order_by("-created_at")
    serializer_class = UserSerializer
    permission_classes = [IsAdminRole]


class ValidateStudentIdsView(APIView):
    """Internal endpoint used by Exam Service to validate assignments."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        supplied_key = request.headers.get("X-Internal-Service-Key", "")
        expected_key = settings.INTERNAL_SERVICE_KEY
        if not expected_key or not hmac.compare_digest(supplied_key, expected_key):
            return Response({"detail": "Invalid internal service credentials."}, status=403)

        student_ids = request.data.get("student_ids")
        if not isinstance(student_ids, list):
            return Response({"detail": "student_ids must be a list."}, status=400)
        try:
            normalized_ids = [uuid.UUID(str(value)) for value in student_ids]
        except (ValueError, TypeError, AttributeError):
            return Response({"detail": "Every student ID must be a valid UUID."}, status=400)

        valid_ids = User.objects.filter(
            id__in=normalized_ids,
            role=User.Role.STUDENT,
            is_active=True,
        ).values_list("id", flat=True)
        return Response({"student_ids": [str(value) for value in valid_ids]})

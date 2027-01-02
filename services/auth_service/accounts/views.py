from django.contrib.auth import get_user_model
import hmac
from collections import defaultdict
from datetime import datetime
import uuid

from django.conf import settings
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.utils import timezone
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import AdminUserCreateSerializer, PasswordChangeSerializer, ProfileUpdateSerializer, RegisterSerializer, UserSerializer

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

    def patch(self, request):
        serializer = ProfileUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(request.user).data)


class PasswordChangeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PasswordChangeSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password"])
        return Response({"detail": "Password updated successfully."})


class IsAdminRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == User.Role.ADMIN
        )


class UserListView(generics.ListCreateAPIView):
    queryset = User.objects.all().order_by("-created_at")
    serializer_class = UserSerializer
    permission_classes = [IsAdminRole]

    def get_serializer_class(self):
        return AdminUserCreateSerializer if self.request.method == "POST" else UserSerializer


class UserStatusView(APIView):
    permission_classes = [IsAdminRole]

    def patch(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({"detail": "User not found."}, status=404)
        active = request.data.get("is_active")
        if not isinstance(active, bool):
            return Response({"is_active": "Provide a boolean value."}, status=400)
        if user.id == request.user.id and not active:
            return Response({"detail": "You cannot deactivate your own account."}, status=400)
        user.is_active = active
        user.save(update_fields=["is_active"])
        return Response(UserSerializer(user).data)


class UserRegistrationHistoryView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        try:
            months = int(request.query_params.get("months", 12))
        except (TypeError, ValueError):
            return Response({"months": "Provide an integer from 1 to 60."}, status=400)
        if not 1 <= months <= 60:
            return Response({"months": "Provide an integer from 1 to 60."}, status=400)

        now = timezone.localtime()
        year, month = now.year, now.month
        for _ in range(months - 1):
            year, month = (year - 1, 12) if month == 1 else (year, month - 1)
        first_month = datetime(year, month, 1, tzinfo=timezone.get_current_timezone())
        grouped = User.objects.filter(created_at__gte=first_month).annotate(
            month=TruncMonth("created_at")
        ).values("month", "role").annotate(total=Count("id"))
        counts = defaultdict(lambda: {"total": 0, "students": 0, "instructors": 0, "admins": 0})
        role_keys = {User.Role.STUDENT: "students", User.Role.INSTRUCTOR: "instructors", User.Role.ADMIN: "admins"}
        for row in grouped:
            key = row["month"].strftime("%Y-%m")
            counts[key]["total"] += row["total"]
            role_key = role_keys.get(row["role"])
            if role_key:
                counts[key][role_key] += row["total"]

        history = []
        for _ in range(months):
            key = f"{year:04d}-{month:02d}"
            history.append({"month": key, **counts[key]})
            year, month = (year + 1, 1) if month == 12 else (year, month + 1)
        return Response({"months": months, "registration_history": history})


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

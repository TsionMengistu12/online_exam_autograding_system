from rest_framework.permissions import BasePermission


class IsInstructorOrAdmin(BasePermission):

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.auth.get("role") in [
            "INSTRUCTOR",
            "ADMIN",
        ]

from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        return request.auth.get("role") == "STUDENT"

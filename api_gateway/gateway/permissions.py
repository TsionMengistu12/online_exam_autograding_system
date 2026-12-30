from rest_framework.permissions import BasePermission


PUBLIC_AUTH_PATHS = {
    "/api/auth/register/",
    "/api/auth/login/",
    "/api/auth/refresh/",
}


class GatewayAuthenticationPermission(BasePermission):
    """Allow public auth operations and require JWT for all other proxy routes."""

    def has_permission(self, request, view):
        if request.method == "OPTIONS" or request.path in PUBLIC_AUTH_PATHS:
            return True
        return bool(request.user and request.user.is_authenticated)

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .serializers import CustomTokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from .views import (
    MeView,
    PasswordChangeView,
    RegisterView,
    UserListView,
    UserRegistrationHistoryView,
    UserStatusView,
    ValidateStudentIdsView,
)


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", CustomTokenObtainPairView.as_view(), name="login"),
    path("refresh/", TokenRefreshView.as_view(), name="refresh"),
    path("me/", MeView.as_view(), name="me"),
    path("password/change/", PasswordChangeView.as_view(), name="password-change"),
    path("users/", UserListView.as_view(), name="users"),
    path("users/registration-history/", UserRegistrationHistoryView.as_view(), name="user-registration-history"),
    path("users/<uuid:user_id>/status/", UserStatusView.as_view(), name="user-status"),
    path("internal/students/validate/", ValidateStudentIdsView.as_view(), name="validate-student-ids"),
]

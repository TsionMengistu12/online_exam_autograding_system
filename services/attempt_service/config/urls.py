from django.urls import path, include

urlpatterns = [
    path("api/attempts/", include("attempts.urls")),
]

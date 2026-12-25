from django.urls import path, include

urlpatterns = [
    path("api/exams/", include("exams.urls")),
]

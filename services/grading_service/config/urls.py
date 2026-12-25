from django.urls import path, include

urlpatterns = [
    path("api/grading/", include("grading.urls")),
]

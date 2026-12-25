from django.urls import path, include

urlpatterns = [
    path("api/questions/", include("questions.urls")),
]

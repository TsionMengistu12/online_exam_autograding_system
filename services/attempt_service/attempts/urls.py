from django.urls import path

from .views import (
    StartAttemptView,
    AttemptDetailView,
    SaveAnswerView,
    SubmitAttemptView,
    MyAttemptsView,
)

urlpatterns = [
    path(
        "exams/<uuid:exam_id>/start/", StartAttemptView.as_view(), name="start-attempt"
    ),
    path("my/", MyAttemptsView.as_view(), name="my-attempts"),
    path("<uuid:attempt_id>/", AttemptDetailView.as_view(), name="attempt-detail"),
    path(
        "<uuid:attempt_id>/answers/<uuid:question_id>/",
        SaveAnswerView.as_view(),
        name="save-answer",
    ),
    path(
        "<uuid:attempt_id>/submit/", SubmitAttemptView.as_view(), name="submit-attempt"
    ),
]

from django.urls import path

from .views import (
    ExamListCreateView,
    ExamDetailView,
    AddExamQuestionsView,
    PublishExamView,
    AvailableExamsView,
    UpcomingExamsView,
)

urlpatterns = [
    path("", ExamListCreateView.as_view(), name="exam-list-create"),
    path("available/", AvailableExamsView.as_view(), name="available-exams"),
    path("upcoming/", UpcomingExamsView.as_view(), name="upcoming-exams"),
    path("<uuid:exam_id>/", ExamDetailView.as_view(), name="exam-detail"),
    path(
        "<uuid:exam_id>/questions/",
        AddExamQuestionsView.as_view(),
        name="add-exam-questions",
    ),
    path("<uuid:exam_id>/publish/", PublishExamView.as_view(), name="publish-exam"),
]

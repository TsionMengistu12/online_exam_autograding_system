from django.urls import path

from .views import (
    GradeAttemptView,
    MyResultsView,
    ResultDetailView,
    InstructorExamResultsView,
    InstructorExamResultsExportView,
)

urlpatterns = [
    path("process/", GradeAttemptView.as_view(), name="grade-attempt"),
    path("my-results/", MyResultsView.as_view(), name="my-results"),
    path("exams/<uuid:exam_id>/results/", InstructorExamResultsView.as_view(), name="instructor-exam-results"),
    path("exams/<uuid:exam_id>/results/export/", InstructorExamResultsExportView.as_view(), name="instructor-exam-results-export"),
    path("results/<uuid:result_id>/", ResultDetailView.as_view(), name="result-detail"),
]

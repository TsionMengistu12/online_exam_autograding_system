from django.urls import path

from .views import (
    DashboardView,
    ExamExportView,
    ExamReportView,
    QuestionReportView,
    ReportServiceHealthView,
    StudentPerformanceView,
)


urlpatterns = [
    path("health/", ReportServiceHealthView.as_view(), name="reporting-health"),
    path("dashboard/", DashboardView.as_view(), name="reports-dashboard"),
    path("exams/<uuid:exam_id>/", ExamReportView.as_view(), name="exam-report"),
    path(
        "exams/<uuid:exam_id>/questions/",
        QuestionReportView.as_view(),
        name="exam-question-report",
    ),
    path("exams/<uuid:exam_id>/export/", ExamExportView.as_view(), name="exam-export"),
    path("students/me/", StudentPerformanceView.as_view(), name="student-performance"),
]

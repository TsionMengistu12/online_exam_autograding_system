from django.urls import path

from .views import (
    GradeAttemptView,
    MyResultsView,
    ResultDetailView,
)

urlpatterns = [
    path("process/", GradeAttemptView.as_view(), name="grade-attempt"),
    path("my-results/", MyResultsView.as_view(), name="my-results"),
    path("results/<uuid:result_id>/", ResultDetailView.as_view(), name="result-detail"),
]

from django.urls import path

from .views import ReportServiceHealthView


urlpatterns = [
    path("health/", ReportServiceHealthView.as_view(), name="reporting-health"),
]

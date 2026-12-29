from django.http import JsonResponse
from django.views import View


class ReportServiceHealthView(View):
    """Expose a lightweight endpoint for checking that reporting is running."""

    def get(self, request):
        return JsonResponse({"status": "ok", "service": "reporting"})

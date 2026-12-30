import csv

import requests
from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.views import View
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ExamAnalytics, QuestionAnalytics
from .serializers import ExamAnalyticsSerializer, QuestionAnalyticsSerializer


def user_role(request):
    return request.auth.get("role") if request.auth else None


def permitted_exam_analytics(request, exam_id):
    analytics = get_object_or_404(ExamAnalytics, exam_id=exam_id)
    role = user_role(request)
    if role == "ADMIN":
        return analytics, None
    if role == "INSTRUCTOR" and str(analytics.instructor_id) == str(request.user.id):
        return analytics, None
    return None, Response(
        {"detail": "You cannot access reports for this exam."},
        status=status.HTTP_403_FORBIDDEN,
    )


class ReportServiceHealthView(View):
    def get(self, request):
        return JsonResponse({"status": "ok", "service": "reporting"})


class DashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        role = user_role(request)
        if role not in ["ADMIN", "INSTRUCTOR"]:
            return Response({"detail": "Only instructors and administrators can view this dashboard."}, status=403)

        rows = ExamAnalytics.objects.all()
        if role == "INSTRUCTOR":
            rows = rows.filter(instructor_id=request.user.id)
        values = list(rows.values("total_attempts", "average_score", "pass_count", "fail_count"))
        exam_count = len(values)
        attempt_count = sum(row["total_attempts"] for row in values)
        pass_count = sum(row["pass_count"] for row in values)
        fail_count = sum(row["fail_count"] for row in values)
        weighted_score = sum(
            row["average_score"] * row["total_attempts"] for row in values
        )
        return Response(
            {
                "total_exams": exam_count,
                "total_attempts": attempt_count,
                "average_score": round(weighted_score / attempt_count, 2) if attempt_count else 0,
                "pass_count": pass_count,
                "fail_count": fail_count,
                "pass_rate": round(pass_count * 100 / attempt_count, 2) if attempt_count else 0,
            }
        )


class ExamReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, exam_id):
        analytics, error = permitted_exam_analytics(request, exam_id)
        if error:
            return error
        return Response(ExamAnalyticsSerializer(analytics).data)


class QuestionReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, exam_id):
        analytics, error = permitted_exam_analytics(request, exam_id)
        if error:
            return error
        rows = QuestionAnalytics.objects.filter(exam_id=analytics.exam_id)
        return Response(QuestionAnalyticsSerializer(rows, many=True).data)


class ExamExportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, exam_id):
        analytics, error = permitted_exam_analytics(request, exam_id)
        if error:
            return error
        questions = QuestionAnalytics.objects.filter(exam_id=analytics.exam_id)
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="exam-{exam_id}-report.csv"'
        writer = csv.writer(response)
        writer.writerow(["exam_id", "total_attempts", "average_score", "highest_score", "lowest_score", "pass_count", "fail_count", "pass_rate"])
        writer.writerow([
            analytics.exam_id,
            analytics.total_attempts,
            analytics.average_score,
            analytics.highest_score,
            analytics.lowest_score,
            analytics.pass_count,
            analytics.fail_count,
            analytics.pass_rate,
        ])
        writer.writerow([])
        writer.writerow(["question_id", "total_responses", "correct_responses", "correct_rate", "difficulty_category"])
        for question in questions:
            writer.writerow([
                question.question_id,
                question.total_responses,
                question.correct_responses,
                question.correct_rate,
                question.difficulty_category,
            ])
        return response


class StudentPerformanceView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if user_role(request) != "STUDENT":
            return Response({"detail": "Only students can view personal performance."}, status=403)
        try:
            response = requests.get(
                f"{settings.GRADING_SERVICE_URL}/api/grading/my-results/",
                headers={"Authorization": request.headers.get("Authorization", "")},
                timeout=10,
            )
        except requests.RequestException:
            return Response({"detail": "Grading Service is unavailable."}, status=503)
        return Response(response.json(), status=response.status_code)

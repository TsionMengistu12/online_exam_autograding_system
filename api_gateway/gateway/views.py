import logging

import requests
from django.conf import settings
from django.http import HttpResponse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTStatelessUserAuthentication
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema

from .permissions import GatewayAuthenticationPermission

logger = logging.getLogger(__name__)
BLOCKED_PATHS = {
    ("auth", "internal"),
    ("exams", "internal"),
    ("grading", "process"),
}


class ServiceProxyView(APIView):
    service_name = None
    authentication_classes = [JWTStatelessUserAuthentication]
    permission_classes = [GatewayAuthenticationPermission]
    http_method_names = ["get", "post", "put", "patch", "delete", "head", "options"]

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, proxy_path=""):
        return self.forward(request, proxy_path)

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def post(self, request, proxy_path=""):
        return self.forward(request, proxy_path)

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def put(self, request, proxy_path=""):
        return self.forward(request, proxy_path)

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def patch(self, request, proxy_path=""):
        return self.forward(request, proxy_path)

    @extend_schema(responses={200: OpenApiTypes.OBJECT, 204: None})
    def delete(self, request, proxy_path=""):
        return self.forward(request, proxy_path)

    @extend_schema(responses={200: OpenApiTypes.OBJECT, 204: None})
    def head(self, request, proxy_path=""):
        return self.forward(request, proxy_path)

    @extend_schema(responses={200: OpenApiTypes.OBJECT, 204: None})
    def options(self, request, proxy_path=""):
        return self.forward(request, proxy_path)

    def forward(self, request, proxy_path):
        service = self.service_name
        if service not in settings.SERVICE_URLS:
            return Response({"detail": "Unknown service."}, status=status.HTTP_404_NOT_FOUND)

        first_segment = proxy_path.strip("/").split("/", maxsplit=1)[0]
        if (service, first_segment) in BLOCKED_PATHS:
            return Response({"detail": "This internal endpoint is not public."}, status=404)

        service_path = {
            "auth": "auth",
            "questions": "questions",
            "exams": "exams",
            "attempts": "attempts",
            "grading": "grading",
            "notifications": "notifications",
            "reports": "reports",
        }[service]
        target_url = f"{settings.SERVICE_URLS[service].rstrip('/')}/api/{service_path}/"
        if proxy_path:
            target_url += proxy_path.lstrip("/")
        if request.META.get("QUERY_STRING"):
            target_url += f"?{request.META['QUERY_STRING']}"

        headers = {}
        for name in ("Authorization", "Accept", "Content-Type", "X-Request-ID"):
            value = request.headers.get(name)
            if value:
                headers[name] = value

        try:
            upstream = requests.request(
                method=request.method,
                url=target_url,
                headers=headers,
                data=request.body if request.body else None,
                timeout=settings.PROXY_TIMEOUT_SECONDS,
                allow_redirects=False,
            )
        except requests.Timeout:
            return Response({"detail": "Upstream service timed out."}, status=504)
        except requests.RequestException:
            logger.exception("Gateway request to %s failed", service)
            return Response({"detail": "Upstream service is unavailable."}, status=503)

        response = HttpResponse(
            upstream.content,
            status=upstream.status_code,
            content_type=upstream.headers.get("Content-Type"),
        )
        for name in ("Location", "Cache-Control", "ETag"):
            if name in upstream.headers:
                response[name] = upstream.headers[name]
        return response

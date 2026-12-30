import json
from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase
from requests import Response as UpstreamResponse
from rest_framework.test import APIClient


def upstream_response(payload=b'{"ok":true}', status_code=200):
    response = UpstreamResponse()
    response.status_code = status_code
    response._content = payload
    response.headers["Content-Type"] = "application/json"
    return response


class GatewayProxyTests(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()

    @patch("gateway.views.requests.request")
    def test_login_is_forwarded_without_jwt(self, mock_request):
        mock_request.return_value = upstream_response()
        response = self.client.post(
            "/api/auth/login/",
            {"email": "student@example.com", "password": "secret"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            mock_request.call_args.kwargs["url"],
            "http://auth-service:8001/api/auth/login/",
        )

    @patch("gateway.views.requests.request")
    def test_authenticated_request_preserves_route_query_and_authorization(self, mock_request):
        mock_request.return_value = upstream_response(b'{"items":[]}')
        self.client.force_authenticate(
            user=SimpleNamespace(id="user-id", is_authenticated=True),
            token={"role": "INSTRUCTOR"},
        )
        response = self.client.get(
            "/api/questions/?difficulty=EASY",
            HTTP_AUTHORIZATION="Bearer test-token",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            mock_request.call_args.kwargs["url"],
            "http://question-service:8002/api/questions/?difficulty=EASY",
        )
        self.assertEqual(
            mock_request.call_args.kwargs["headers"]["Authorization"],
            "Bearer test-token",
        )

    @patch("gateway.views.requests.request")
    def test_internal_endpoints_are_not_publicly_forwarded(self, mock_request):
        self.client.force_authenticate(
            user=SimpleNamespace(id="user-id", is_authenticated=True),
            token={"role": "INSTRUCTOR"},
        )
        response = self.client.post("/api/grading/process/", {}, format="json")
        self.assertEqual(response.status_code, 404)
        mock_request.assert_not_called()

    def test_gateway_openapi_and_swagger_pages_load(self):
        schema = self.client.get("/api/schema/", HTTP_ACCEPT="application/json")
        docs = self.client.get("/api/docs/")
        self.assertEqual(schema.status_code, 200)
        self.assertTrue(json.loads(schema.content)["openapi"].startswith("3."))
        self.assertEqual(docs.status_code, 200)

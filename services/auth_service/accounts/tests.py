from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from django.test import SimpleTestCase
from rest_framework import status

User = get_user_model()


class AuthAPITests(APITestCase):

    def test_student_registration(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": "student@example.com",
                "first_name": "Test",
                "last_name": "Student",
                "password": "StrongPass123!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        user = User.objects.get(email="student@example.com")

        self.assertEqual(user.role, User.Role.STUDENT)
        self.assertTrue(user.check_password("StrongPass123!"))

    def test_registration_cannot_assign_admin_role(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": "attacker@example.com",
                "password": "StrongPass123!",
                "role": "ADMIN",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        user = User.objects.get(email="attacker@example.com")
        self.assertEqual(user.role, User.Role.STUDENT)


class ApiDocumentationTests(SimpleTestCase):
    def test_openapi_schema_and_swagger_ui_load(self):
        schema = self.client.get("/api/schema/", HTTP_ACCEPT="application/json")
        docs = self.client.get("/api/docs/")
        self.assertEqual(schema.status_code, 200)
        self.assertTrue(schema.json()["openapi"].startswith("3."))
        self.assertIn("/api/auth/login/", schema.json()["paths"])
        self.assertEqual(docs.status_code, 200)

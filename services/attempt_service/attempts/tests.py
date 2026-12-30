from django.test import SimpleTestCase


class ApiDocumentationTests(SimpleTestCase):
    def test_openapi_schema_and_swagger_ui_load(self):
        schema = self.client.get("/api/schema/", HTTP_ACCEPT="application/json")
        docs = self.client.get("/api/docs/")
        self.assertEqual(schema.status_code, 200)
        self.assertTrue(schema.json()["openapi"].startswith("3."))
        self.assertIn("/api/attempts/exams/{exam_id}/start/", schema.json()["paths"])
        self.assertEqual(docs.status_code, 200)

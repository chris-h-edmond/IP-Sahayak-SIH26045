import unittest

from app.api.v1.health import health, models_status
from app.main import app


class ApiSurfaceTests(unittest.TestCase):
    def test_required_routes_are_registered(self):
        paths = app.openapi()["paths"]
        for path in ("/api/v1/health", "/api/v1/models/status", "/api/v1/chat", "/api/v1/chat/history", "/api/v1/formulation/classify", "/api/v1/documents", "/api/v1/feedback"):
            self.assertIn(path, paths)

    def test_chat_request_schema_restricts_jurisdiction_and_language(self):
        schema = app.openapi()["components"]["schemas"]
        self.assertIn("INDIA", schema["Jurisdiction"]["enum"])
        self.assertIn("HINDI", schema["Language"]["enum"])

    def test_health_reports_database_unavailable_without_crashing(self):
        result = health()
        self.assertEqual(result["database"], "unavailable")
        self.assertEqual(result["status"], "degraded")

    def test_model_status_does_not_expose_secret(self):
        result = models_status()
        self.assertNotIn("gemini_api_key", result)
        self.assertNotIn("api_key", str(result).lower())


if __name__ == "__main__":
    unittest.main()

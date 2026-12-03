import unittest
from unittest.mock import patch

from app.api.v1.health import health, models_status
from app.main import app
from app.core.config import settings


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
        with patch("app.api.v1.health.engine", None):
            result = health()
        self.assertEqual(result["database"], "unavailable")
        self.assertEqual(result["status"], "degraded")

    def test_model_status_does_not_expose_secret(self):
        result = models_status()
        self.assertNotIn("gemini_api_key", result)
        self.assertNotIn("api_key", str(result).lower())

    def test_chat_preflight_allows_loopback_frontend_origin(self):
        self.assertIn("http://127.0.0.1:3000", settings.cors_origin_list)
        self.assertIn("http://localhost:3000", settings.cors_origin_list)


if __name__ == "__main__":
    unittest.main()

import unittest

from app import app


class MonitoringAPITest(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_health(self):
        response = self.client.get("/api/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["status"],
            "online"
        )

    def test_api_index(self):
        response = self.client.get("/api")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "/api/services",
            response.get_json()["endpoints"]
        )

    def test_services(self):
        response = self.client.get("/api/services")

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        names = [
            service["name"]
            for service in data["services"]
        ]

        self.assertIn("apache2", names)
        self.assertIn("suricata", names)
        self.assertIn("fail2ban", names)


if __name__ == "__main__":
    unittest.main()

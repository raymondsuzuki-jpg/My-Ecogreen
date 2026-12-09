"""Basic route checks for the EcoGreen Phase 1 foundation."""

import unittest

from app import create_app


class EcoGreenRouteTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config.update(TESTING=True)
        self.client = self.app.test_client()

    def test_main_pages_load(self):
        for path in ("/", "/community", "/leaderboard", "/convert", "/notifications", "/settings"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)

    def test_home_contains_ecogreen_heading(self):
        response = self.client.get("/")
        self.assertIn(b"ECOGREEN", response.data)
        self.assertIn(b"Your impact starts here.", response.data)


if __name__ == "__main__":
    unittest.main()

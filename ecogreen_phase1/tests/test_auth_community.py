"""Integration tests for EcoGreen authentication and Community persistence."""

import os
import tempfile
import unittest

from app import app
from database import init_db


class EcoGreenAuthCommunityTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = os.path.join(self.temp_dir.name, "test.sqlite3")
        self.upload_path = os.path.join(self.temp_dir.name, "uploads")

        app.config.update(
            TESTING=True,
            DATABASE=self.database_path,
            UPLOAD_FOLDER=self.upload_path,
            SECRET_KEY="test-secret-key",
        )
        init_db(app)
        self.client = app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def csrf_token(self):
        with self.client.session_transaction() as current_session:
            return current_session.get("csrf_token", "")

    def create_account(self):
        self.client.get("/signup")
        token = self.csrf_token()
        response = self.client.post(
            "/signup",
            data={
                "csrf_token": token,
                "firstname": "Test Green Member",
                "email": "green.member@example.test",
                "password": "correct-horse-42",
                "repeat-password": "correct-horse-42",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Test Green Member", response.data)
        return response

    def test_blank_signup_fields_are_marked(self):
        self.client.get("/signup")
        response = self.client.post(
            "/signup",
            data={
                "csrf_token": self.csrf_token(),
                "firstname": "",
                "email": "",
                "password": "",
                "repeat-password": "",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.count(b'aria-invalid="true"'), 4)
        self.assertIn(b"Full Name must be filled.", response.data)
        self.assertIn(b"Email must be filled.", response.data)
        self.assertIn(b"Enter a valid password.", response.data)
        self.assertIn(b"This field must be filled.", response.data)

    def test_signup_validation_marks_fields_and_preserves_non_secret_values(self):
        self.client.get("/signup")
        response = self.client.post(
            "/signup",
            data={
                "csrf_token": self.csrf_token(),
                "firstname": "Test Green Member",
                "email": "green.member@example.test",
                "password": "correct-horse-42",
                "repeat-password": "different-horse-42",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'value="Test Green Member"', response.data)
        self.assertIn(b'value="green.member@example.test"', response.data)
        self.assertEqual(response.data.count(b'aria-invalid="true"'), 2)
        self.assertIn(b"Passwords do not match.", response.data)
        self.assertNotIn(b'value="correct-horse-42"', response.data)

    def test_login_mismatch_marks_email_and_password_and_preserves_email(self):
        self.create_account()
        self.client.post(
            "/logout",
            data={"csrf_token": self.csrf_token()},
        )
        self.client.get("/login")
        response = self.client.post(
            "/login",
            data={
                "csrf_token": self.csrf_token(),
                "email": "green.member@example.test",
                "password": "incorrect-horse-42",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'value="green.member@example.test"', response.data)
        self.assertIn(b"Email and password do not match.", response.data)
        self.assertEqual(response.data.count(b'aria-invalid="true"'), 2)
        self.assertNotIn(b'value="incorrect-horse-42"', response.data)

    def test_signup_login_logout_and_protected_pages(self):
        self.create_account()

        dashboard = self.client.get("/")
        self.assertEqual(dashboard.status_code, 200)
        self.assertIn(b"Test Green Member", dashboard.data)
        self.assertIn(b">0<", dashboard.data)

        token = self.csrf_token()
        logout = self.client.post(
            "/logout",
            data={"csrf_token": token},
            follow_redirects=True,
        )
        self.assertEqual(logout.status_code, 200)
        self.assertIn(b"Login", logout.data)

        protected = self.client.get("/community")
        self.assertEqual(protected.status_code, 302)
        self.assertIn("/login", protected.headers["Location"])

        self.client.get("/login")
        login = self.client.post(
            "/login",
            data={
                "csrf_token": self.csrf_token(),
                "email": "GREEN.MEMBER@example.test",
                "password": "correct-horse-42",
            },
            follow_redirects=True,
        )
        self.assertEqual(login.status_code, 200)
        self.assertIn(b"Test Green Member", login.data)

    def test_posts_likes_and_comments_survive_page_refresh(self):
        self.create_account()

        post_response = self.client.post(
            "/api/community/posts",
            data={
                "message": "I planted two indigenous trees today.",
                "category": "Tree Planting",
            },
            headers={"X-CSRF-Token": self.csrf_token()},
        )
        self.assertEqual(post_response.status_code, 201)
        post_id = post_response.get_json()["post"]["id"]

        like_url = f"/api/community/posts/{post_id}/like"
        first_like = self.client.post(
            like_url,
            headers={"X-CSRF-Token": self.csrf_token()},
        )
        self.assertEqual(first_like.status_code, 200)
        self.assertTrue(first_like.get_json()["liked"])

        comment_url = f"/api/community/posts/{post_id}/comments"
        comment = self.client.post(
            comment_url,
            json={"body": "Great work. Keep it growing!"},
            headers={"X-CSRF-Token": self.csrf_token()},
        )
        self.assertEqual(comment.status_code, 201)

        refreshed_page = self.client.get("/community")
        self.assertIn(b"I planted two indigenous trees today.", refreshed_page.data)
        self.assertIn(b"Great work. Keep it growing!", refreshed_page.data)
        self.assertIn(b'aria-pressed="true"', refreshed_page.data)

        second_like = self.client.post(
            like_url,
            headers={"X-CSRF-Token": self.csrf_token()},
        )
        self.assertEqual(second_like.status_code, 200)
        self.assertFalse(second_like.get_json()["liked"])

    def test_feedback_is_saved_to_sqlite(self):
        self.create_account()

        response = self.client.post(
            "/api/feedback",
            json={
                "rating": 5,
                "message": "The Community page is useful.",
                "is_public": False,
            },
            headers={"X-CSRF-Token": self.csrf_token()},
        )
        self.assertEqual(response.status_code, 201)

        import sqlite3
        db = sqlite3.connect(self.database_path)
        try:
            saved = db.execute(
                "SELECT rating, message, is_public FROM feedback"
            ).fetchone()
        finally:
            db.close()

        self.assertEqual(saved, (5, "The Community page is useful.", 0))


if __name__ == "__main__":
    unittest.main()

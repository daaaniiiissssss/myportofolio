from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase


class TokenAuthTest(APITestCase):
    """Alur token yang dipakai aplikasi Flutter (Assignment 9)."""

    def setUp(self):
        self.owner = User.objects.create_superuser(
            "owner", "owner@example.com", "test-password"
        )
        self.visitor = User.objects.create_user(
            "visitor", "visitor@example.com", "test-password"
        )
        self.payload = {
            "title": "Backend Intern",
            "description": "Built APIs",
            "category": "internship",
            "thumbnail": "",
        }

    def _token_for(self, username):
        response = self.client.post(
            "/api/v1/auth/token/",
            {"username": username, "password": "test-password"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return response.data["token"]

    def test_wrong_credentials_return_400(self):
        response = self.client.post(
            "/api/v1/auth/token/",
            {"username": "owner", "password": "salah"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_read_is_public(self):
        response = self.client.get("/api/v1/experiences/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_post_without_token_is_401(self):
        response = self.client.post(
            "/api/v1/experiences/", self.payload, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_post_with_owner_token_creates_entry(self):
        token = self._token_for("owner")
        response = self.client.post(
            "/api/v1/experiences/",
            self.payload,
            format="json",
            HTTP_AUTHORIZATION=f"Token {token}",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["title"], "Backend Intern")

    def test_post_with_visitor_token_is_403(self):
        token = self._token_for("visitor")
        response = self.client.post(
            "/api/v1/experiences/",
            self.payload,
            format="json",
            HTTP_AUTHORIZATION=f"Token {token}",
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_deleted_token_is_401(self):
        token = self._token_for("owner")
        Token.objects.filter(key=token).delete()
        response = self.client.post(
            "/api/v1/experiences/",
            self.payload,
            format="json",
            HTTP_AUTHORIZATION=f"Token {token}",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_logout_invalidates_token(self):
        token = self._token_for("owner")
        response = self.client.post(
            "/api/v1/auth/logout/", HTTP_AUTHORIZATION=f"Token {token}"
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Token.objects.filter(key=token).exists())
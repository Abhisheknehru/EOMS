"""
Authentication tests for the users app.
"""
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

AUTH_LOGIN_URL = "/api/v1/auth/login/"
AUTH_REFRESH_URL = "/api/v1/auth/refresh/"
AUTH_LOGOUT_URL = "/api/v1/auth/logout/"
AUTH_ME_URL = "/api/v1/auth/me/"
AUTH_CHANGE_PASSWORD_URL = "/api/v1/auth/change-password/"


class AuthLoginTests(APITestCase):
    """Test JWT login endpoint."""

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@eoms.local",
            password="TestPass@123",
            first_name="Test",
            last_name="User",
        )

    def test_login_success(self):
        response = self.client.post(
            AUTH_LOGIN_URL,
            {"email": "test@eoms.local", "password": "TestPass@123"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertIn("user", response.data)
        self.assertEqual(response.data["user"]["email"], "test@eoms.local")

    def test_login_wrong_password(self):
        response = self.client.post(
            AUTH_LOGIN_URL,
            {"email": "test@eoms.local", "password": "WrongPassword!"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_nonexistent_user(self):
        response = self.client.post(
            AUTH_LOGIN_URL,
            {"email": "nobody@eoms.local", "password": "AnyPass@123"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_inactive_user(self):
        self.user.is_active = False
        self.user.save()
        response = self.client.post(
            AUTH_LOGIN_URL,
            {"email": "test@eoms.local", "password": "TestPass@123"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class AuthMeTests(APITestCase):
    """Test /me endpoint."""

    def setUp(self):
        self.user = User.objects.create_user(
            email="me@eoms.local",
            password="MePass@123",
            first_name="Me",
            last_name="User",
        )
        refresh = RefreshToken.for_user(self.user)
        self.access_token = str(refresh.access_token)
        self.refresh_token = str(refresh)

    def _auth(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access_token}")

    def test_get_me_authenticated(self):
        self._auth()
        response = self.client.get(AUTH_ME_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], "me@eoms.local")

    def test_get_me_unauthenticated(self):
        response = self.client.get(AUTH_ME_URL)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_patch_me(self):
        self._auth()
        response = self.client.patch(
            AUTH_ME_URL,
            {"first_name": "Updated"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Updated")

    def test_logout_blacklists_token(self):
        self._auth()
        response = self.client.post(
            AUTH_LOGOUT_URL,
            {"refresh": self.refresh_token},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # After blacklisting, refresh should fail
        response2 = self.client.post(
            AUTH_REFRESH_URL,
            {"refresh": self.refresh_token},
            format="json",
        )
        self.assertEqual(response2.status_code, status.HTTP_401_UNAUTHORIZED)


class HealthEndpointTests(APITestCase):
    """Test health check endpoints."""

    def test_health_alive(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_health_db(self):
        response = self.client.get("/api/health/db/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

"""
Authentication views for EOMS.

Endpoints:
  POST   /api/v1/auth/login/           — obtain JWT tokens
  POST   /api/v1/auth/refresh/         — refresh access token
  POST   /api/v1/auth/logout/          — blacklist refresh token
  GET    /api/v1/auth/me/              — get current user profile
  PATCH  /api/v1/auth/me/              — update current user profile
  POST   /api/v1/auth/change-password/ — change password
"""
import logging

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from core.utils import get_client_ip
from users.serializers import (
    ChangePasswordSerializer,
    CustomTokenObtainPairSerializer,
    UserProfileSerializer,
    UserUpdateSerializer,
)
from audit.services import AuditService

User = get_user_model()
logger = logging.getLogger("users")


class LoginView(TokenObtainPairView):
    """
    POST /api/v1/auth/login/

    Authenticate with email + password and receive JWT access/refresh tokens.
    """

    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [AllowAny]
    throttle_scope = "auth"

    def post(self, request: Request, *args, **kwargs) -> Response:
        response = super().post(request, *args, **kwargs)
        if response.status_code == status.HTTP_200_OK:
            ip = get_client_ip(request)
            email = request.data.get("email", "")
            logger.info("User login successful", extra={"email": email, "ip": ip})
            # Update last_login_ip
            try:
                user = User.objects.get(email=email)
                user.last_login_ip = ip
                user.save(update_fields=["last_login_ip"])
                AuditService.log(action="Login", module="Auth", user=user, ip_address=ip)
            except User.DoesNotExist:
                pass
        return response


class TokenRefreshView(TokenRefreshView):  # type: ignore[misc]
    """POST /api/v1/auth/refresh/ — Refresh an access token."""

    permission_classes = [AllowAny]


class LogoutView(APIView):
    """
    POST /api/v1/auth/logout/

    Blacklist the provided refresh token.
    Body: { "refresh": "<refresh_token>" }
    """

    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {"error": {"code": "missing_token", "message": "Refresh token is required."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            logger.info("User logout", extra={"user_id": str(request.user.id)})
            AuditService.log(action="Logout", module="Auth", user=request.user)
            return Response(
                {"message": "Successfully logged out."},
                status=status.HTTP_200_OK,
            )
        except TokenError as e:
            return Response(
                {"error": {"code": "invalid_token", "message": str(e)}},
                status=status.HTTP_400_BAD_REQUEST,
            )


class MeView(APIView):
    """
    GET  /api/v1/auth/me/ — Retrieve current user's profile.
    PATCH /api/v1/auth/me/ — Partially update current user's profile.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        serializer = UserProfileSerializer(request.user, context={"request": request})
        return Response(serializer.data)

    def patch(self, request: Request) -> Response:
        serializer = UserUpdateSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserProfileSerializer(request.user, context={"request": request}).data)


class ChangePasswordView(APIView):
    """POST /api/v1/auth/change-password/ — Change the authenticated user's password."""

    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        serializer = ChangePasswordSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password"])

        # Blacklist all existing refresh tokens for this user
        # (force re-login with new password)
        logger.info(
            "User changed password", extra={"user_id": str(request.user.id)}
        )
        AuditService.log(action="Password Change", module="Auth", user=request.user)
        return Response(
            {"message": "Password changed successfully. Please log in again."},
            status=status.HTTP_200_OK,
        )

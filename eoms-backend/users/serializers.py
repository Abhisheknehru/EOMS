"""
User serializers — authentication and profile.
"""
from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for reading user profile data."""

    full_name = serializers.ReadOnlyField()
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "phone_number",
            "avatar",
            "is_active",
            "date_joined",
            "last_login",
            "roles",
        ]
        read_only_fields = ["id", "email", "date_joined", "last_login", "is_active"]

    def get_roles(self, obj) -> list[dict]:
        roles = [
            {"id": str(ur.role.id), "name": ur.role.name}
            for ur in obj.get_roles()
        ]
        # Superusers automatically get frontend System Admin access
        if obj.is_superuser and not any(r["name"] == "System Admin" for r in roles):
            roles.append({"id": "superuser-override", "name": "System Admin"})
        return roles


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile (no email/password changes here)."""

    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone_number", "avatar"]


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for changing own password."""

    current_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(write_only=True, required=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True, required=True)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "New passwords do not match."}
            )
        return attrs

    def validate_current_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom JWT serializer that adds user data to the token response.
    Response shape:
    {
        "access": "...",
        "refresh": "...",
        "user": { ... }
    }
    """

    def validate(self, attrs):
        data = super().validate(attrs)
        user_data = UserProfileSerializer(self.user, context=self.context).data
        data["user"] = user_data
        return data

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Add custom claims to JWT payload
        token["email"] = user.email
        token["full_name"] = user.get_full_name()
        return token

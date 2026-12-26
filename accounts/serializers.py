"""Serializers for authentication, profiles, and user summaries."""

import re
from urllib.parse import urlparse

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers

from accounts.models import Profile
from accounts.services import normalize_email
from core.upload_validators import validate_and_sanitize_image

User = get_user_model()

USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,30}$")


def get_avatar_url(profile: Profile | None) -> str | None:
    """Return relative media URL for avatar if present."""
    if profile and profile.avatar:
        return profile.avatar.url
    return None


class RegisterSerializer(serializers.Serializer):
    """Validate new user registration inputs."""

    username = serializers.CharField(min_length=3, max_length=30)
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, min_length=8, max_length=128)
    display_name = serializers.CharField(
        max_length=80, required=False, allow_blank=True, default=""
    )

    def validate_username(self, value: str) -> str:
        cleaned = value.strip()
        if not USERNAME_RE.match(cleaned):
            raise serializers.ValidationError(
                "Username must be 3-30 characters and use only letters, numbers, '.', '_' or '-'."
            )
        if User.objects.filter(username__iexact=cleaned).exists():
            raise serializers.ValidationError("This username is already taken.")
        return cleaned

    def validate_email(self, value: str) -> str:
        normalized = normalize_email(value)
        if User.objects.filter(email__iexact=normalized).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return normalized

    def validate_display_name(self, value: str) -> str:
        return value.strip()

    def validate(self, attrs):
        candidate = User(
            username=attrs.get("username", ""),
            email=attrs.get("email", ""),
        )
        try:
            validate_password(attrs["password"], user=candidate)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": list(exc.messages)}) from exc
        return attrs


class LoginSerializer(serializers.Serializer):
    """Validate login credentials format."""

    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, max_length=128)

    def validate_username(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Username is required.")
        return cleaned


class PublicUserSummarySerializer(serializers.ModelSerializer):
    """Public-safe user summary used in lists, post authors, comments, and search."""

    display_name = serializers.SerializerMethodField()
    avatar_url = serializers.SerializerMethodField()
    bio = serializers.SerializerMethodField()
    followers_count = serializers.IntegerField(read_only=True)
    following_count = serializers.IntegerField(read_only=True)
    posts_count = serializers.IntegerField(read_only=True)
    is_following = serializers.BooleanField(read_only=True)
    is_self = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "display_name",
            "avatar_url",
            "bio",
            "followers_count",
            "following_count",
            "posts_count",
            "is_following",
            "is_self",
        ]

    def get_display_name(self, obj) -> str:
        profile = getattr(obj, "profile", None)
        if profile and profile.display_name:
            return profile.display_name
        return obj.username

    def get_avatar_url(self, obj) -> str | None:
        return get_avatar_url(getattr(obj, "profile", None))

    def get_bio(self, obj) -> str:
        profile = getattr(obj, "profile", None)
        return profile.bio if profile else ""

    def get_is_self(self, obj) -> bool:
        request = self.context.get("request")
        return bool(request and request.user.is_authenticated and request.user.id == obj.id)


class PublicProfileDetailSerializer(PublicUserSummarySerializer):
    """Full public profile representation (never exposes email or private fields)."""

    website = serializers.SerializerMethodField()
    location = serializers.SerializerMethodField()
    date_joined = serializers.DateTimeField(read_only=True)

    class Meta(PublicUserSummarySerializer.Meta):
        fields = PublicUserSummarySerializer.Meta.fields + [
            "website",
            "location",
            "date_joined",
        ]

    def get_website(self, obj) -> str:
        profile = getattr(obj, "profile", None)
        return profile.website if profile else ""

    def get_location(self, obj) -> str:
        profile = getattr(obj, "profile", None)
        return profile.location if profile else ""


class AuthUserSerializer(PublicProfileDetailSerializer):
    """Private current-user representation for /api/auth/me/, login, and register."""

    email = serializers.EmailField(read_only=True)

    class Meta(PublicProfileDetailSerializer.Meta):
        fields = PublicProfileDetailSerializer.Meta.fields + ["email"]


class ProfileUpdateSerializer(serializers.ModelSerializer):
    """Validate and update the authenticated user's own Profile."""

    avatar = serializers.ImageField(required=False, allow_null=True)
    remove_avatar = serializers.BooleanField(required=False, write_only=True, default=False)

    class Meta:
        model = Profile
        fields = ["display_name", "bio", "avatar", "remove_avatar", "website", "location"]

    def validate_display_name(self, value: str) -> str:
        return value.strip()

    def validate_bio(self, value: str) -> str:
        return value.strip()

    def validate_location(self, value: str) -> str:
        return value.strip()

    def validate_website(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            return ""
        parsed = urlparse(cleaned)
        if parsed.scheme.lower() not in {"http", "https"} or not parsed.netloc:
            raise serializers.ValidationError(
                "Website must be a valid http:// or https:// URL."
            )
        return cleaned

    def validate_avatar(self, value):
        if value is None:
            return None
        try:
            return validate_and_sanitize_image(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages[0]) from exc

    @transaction.atomic
    def update(self, instance: Profile, validated_data):
        remove_avatar = validated_data.pop("remove_avatar", False)
        new_avatar = validated_data.pop("avatar", serializers.empty)

        old_avatar_name = instance.avatar.name if instance.avatar else None
        old_avatar_storage = instance.avatar.storage if instance.avatar else None
        should_delete_old = False

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if remove_avatar or new_avatar is None:
            if old_avatar_name:
                should_delete_old = True
            instance.avatar = None
        elif new_avatar is not serializers.empty:
            if old_avatar_name:
                should_delete_old = True
            instance.avatar = new_avatar

        instance.save()

        if should_delete_old and old_avatar_name and old_avatar_storage:
            transaction.on_commit(lambda: old_avatar_storage.delete(old_avatar_name))

        return instance

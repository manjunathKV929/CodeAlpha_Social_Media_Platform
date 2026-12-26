"""Serializers for posts and comments."""

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers

from core.upload_validators import validate_and_sanitize_image
from social.models import Comment, Post

User = get_user_model()


class AuthorSummarySerializer(serializers.ModelSerializer):
    """Minimal public author fields embedded inside posts and comments."""

    display_name = serializers.SerializerMethodField()
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "display_name", "avatar_url"]

    def get_display_name(self, obj) -> str:
        profile = getattr(obj, "profile", None)
        if profile and profile.display_name:
            return profile.display_name
        return obj.username

    def get_avatar_url(self, obj) -> str | None:
        profile = getattr(obj, "profile", None)
        if profile and profile.avatar:
            return profile.avatar.url
        return None


class PostSerializer(serializers.ModelSerializer):
    """Read/write serializer for posts with server-derived counts and safe uploads."""

    author = AuthorSummarySerializer(read_only=True)
    image = serializers.ImageField(required=False, allow_null=True, write_only=True)
    remove_image = serializers.BooleanField(required=False, default=False, write_only=True)
    image_url = serializers.SerializerMethodField()
    likes_count = serializers.IntegerField(read_only=True)
    comments_count = serializers.IntegerField(read_only=True)
    is_liked = serializers.BooleanField(read_only=True)
    is_author = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            "id",
            "author",
            "content",
            "image",
            "remove_image",
            "image_url",
            "likes_count",
            "comments_count",
            "is_liked",
            "is_author",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "author", "created_at", "updated_at"]

    def validate_content(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Post content cannot be blank.")
        if len(cleaned) > Post.MAX_CONTENT_LENGTH:
            raise serializers.ValidationError(
                f"Post content must not exceed {Post.MAX_CONTENT_LENGTH} characters."
            )
        return cleaned

    def validate_image(self, value):
        if value is None:
            return None
        try:
            return validate_and_sanitize_image(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages[0]) from exc

    def get_image_url(self, obj: Post) -> str | None:
        if obj.image:
            return obj.image.url
        return None

    def get_is_author(self, obj: Post) -> bool:
        request = self.context.get("request")
        return bool(request and request.user.is_authenticated and request.user.id == obj.author_id)

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop("remove_image", None)
        return Post.objects.create(**validated_data)

    @transaction.atomic
    def update(self, instance: Post, validated_data):
        remove_image = validated_data.pop("remove_image", False)
        new_image = validated_data.pop("image", serializers.empty)

        old_image_name = instance.image.name if instance.image else None
        old_image_storage = instance.image.storage if instance.image else None
        should_delete_old = False

        if "content" in validated_data:
            instance.content = validated_data["content"]

        if remove_image or new_image is None:
            if old_image_name:
                should_delete_old = True
            instance.image = None
        elif new_image is not serializers.empty:
            if old_image_name:
                should_delete_old = True
            instance.image = new_image

        instance.save()

        if should_delete_old and old_image_name and old_image_storage:
            transaction.on_commit(lambda: old_image_storage.delete(old_image_name))

        return instance


class CommentSerializer(serializers.ModelSerializer):
    """Serializer for post comments."""

    author = AuthorSummarySerializer(read_only=True)
    is_author = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            "id",
            "post",
            "author",
            "content",
            "is_author",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "post", "author", "created_at", "updated_at"]

    def validate_content(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Comment content cannot be blank.")
        if len(cleaned) > Comment.MAX_CONTENT_LENGTH:
            raise serializers.ValidationError(
                f"Comment content must not exceed {Comment.MAX_CONTENT_LENGTH} characters."
            )
        return cleaned

    def get_is_author(self, obj: Comment) -> bool:
        request = self.context.get("request")
        return bool(request and request.user.is_authenticated and request.user.id == obj.author_id)

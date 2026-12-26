"""Models for posts, comments, likes, and follow relationships."""

import os
import uuid

from django.conf import settings
from django.db import models, transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver


def post_image_upload_path(instance, filename: str) -> str:
    """Store post images under a generated UUID filename."""
    ext = os.path.splitext(filename)[1].lower()
    if ext not in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
        ext = ".png"
    return f"uploads/posts/{uuid.uuid4().hex}{ext}"


class Post(models.Model):
    """User-authored post with required text and optional image attachment."""

    MAX_CONTENT_LENGTH = 2000

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
    )
    content = models.TextField(max_length=MAX_CONTENT_LENGTH)
    image = models.ImageField(upload_to=post_image_upload_path, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["-created_at"], name="post_created_idx"),
            models.Index(fields=["author", "-created_at"], name="post_author_created_idx"),
        ]

    def __str__(self) -> str:
        return f"Post({self.id}) by {self.author.username}"


class Comment(models.Model):
    """User comment attached to a post."""

    MAX_CONTENT_LENGTH = 1000

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    content = models.TextField(max_length=MAX_CONTENT_LENGTH)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at", "id"]
        indexes = [
            models.Index(fields=["post", "created_at"], name="comment_post_created_idx"),
        ]

    def __str__(self) -> str:
        return f"Comment({self.id}) on Post({self.post_id})"


class Like(models.Model):
    """Unique like from a user to a post."""

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="likes",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="likes",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "post"],
                name="unique_user_post_like",
            ),
        ]
        indexes = [
            models.Index(fields=["post", "user"], name="like_post_user_idx"),
        ]

    def __str__(self) -> str:
        return f"Like(user={self.user_id}, post={self.post_id})"


class Follow(models.Model):
    """Directed follow relationship: follower -> following."""

    follower = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="following_relationships",
    )
    following = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="follower_relationships",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["follower", "following"],
                name="unique_follow_relationship",
            ),
            models.CheckConstraint(
                condition=~models.Q(follower=models.F("following")),
                name="prevent_self_follow",
            ),
        ]
        indexes = [
            models.Index(fields=["following", "created_at"], name="follow_following_idx"),
            models.Index(fields=["follower", "created_at"], name="follow_follower_idx"),
        ]

    def __str__(self) -> str:
        return f"Follow({self.follower_id} -> {self.following_id})"


@receiver(post_delete, sender=Post)
def cleanup_post_image_on_delete(sender, instance: Post, **kwargs) -> None:
    """Delete post image file from storage after Post row deletion commits."""
    if instance.image and instance.image.name:
        storage = instance.image.storage
        name = instance.image.name
        transaction.on_commit(lambda: storage.delete(name))

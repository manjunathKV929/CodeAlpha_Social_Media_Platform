"""Models for user accounts and public profiles."""

import os
import uuid

from django.conf import settings
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver


def avatar_upload_path(instance, filename: str) -> str:
    """Store avatars under a generated UUID filename."""
    ext = os.path.splitext(filename)[1].lower()
    if ext not in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
        ext = ".png"
    return f"uploads/avatars/{uuid.uuid4().hex}{ext}"


class Profile(models.Model):
    """Public profile extending Django's built-in User model one-to-one."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    display_name = models.CharField(max_length=80, blank=True, default="")
    bio = models.TextField(max_length=500, blank=True, default="")
    avatar = models.ImageField(upload_to=avatar_upload_path, blank=True, null=True)
    website = models.URLField(max_length=200, blank=True, default="")
    location = models.CharField(max_length=80, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["user__username"]

    def __str__(self) -> str:
        return f"Profile({self.user.username})"


@receiver(post_delete, sender=Profile)
def cleanup_profile_avatar_on_delete(sender, instance: Profile, **kwargs) -> None:
    """Delete avatar file from storage after Profile row deletion commits."""
    if instance.avatar and instance.avatar.name:
        storage = instance.avatar.storage
        name = instance.avatar.name
        from django.db import transaction

        transaction.on_commit(lambda: storage.delete(name))

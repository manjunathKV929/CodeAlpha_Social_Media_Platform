"""Business services for user registration and profile management."""

import logging

from django.contrib.auth import get_user_model
from django.db import transaction

from accounts.models import Profile

logger = logging.getLogger("connectsphere")
User = get_user_model()


def normalize_email(email: str) -> str:
    """Normalize email addresses consistently for storage and uniqueness checks."""
    return email.strip().lower()


@transaction.atomic
def register_user(*, username: str, email: str, password: str, display_name: str = ""):
    """Create a Django User via create_user and initialize its Profile atomically."""
    normalized_email = normalize_email(email)
    user = User.objects.create_user(
        username=username.strip(),
        email=normalized_email,
        password=password,
    )
    Profile.objects.create(
        user=user,
        display_name=display_name.strip() if display_name else user.username,
    )
    logger.info("Registered new user id=%s", user.id)
    return user


def ensure_profile(user) -> Profile:
    """Return the user's Profile, creating a default one if missing (e.g. CLI-created superuser)."""
    profile, _ = Profile.objects.get_or_create(
        user=user,
        defaults={"display_name": user.username},
    )
    return profile

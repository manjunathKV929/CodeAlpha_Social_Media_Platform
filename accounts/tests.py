"""Tests for authentication, user search, public profiles, and relationship lists."""

import io
import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from rest_framework.test import APIClient

from accounts.models import Profile
from accounts.services import register_user
from social.models import Follow

User = get_user_model()


def build_png_file(name="avatar.png", size=(48, 48)) -> SimpleUploadedFile:
    buf = io.BytesIO()
    Image.new("RGB", size, (16, 185, 129)).save(buf, format="PNG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")


class AuthenticationTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def test_registration_creates_user_hashed_password_and_profile(self):
        res = self.client.post(
            "/api/auth/register/",
            {
                "username": "Alice_01",
                "email": "Alice.Example@Example.COM ",
                "password": "VeryStrongPassword!9",
                "display_name": "Alice Cooper",
            },
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["username"], "Alice_01")
        self.assertEqual(res.data["email"], "alice.example@example.com")
        self.assertEqual(res.data["display_name"], "Alice Cooper")

        user = User.objects.get(username="Alice_01")
        self.assertNotEqual(user.password, "VeryStrongPassword!9")
        self.assertTrue(user.check_password("VeryStrongPassword!9"))
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_duplicate_username_and_email_rejected(self):
        register_user(
            username="alice",
            email="alice@example.com",
            password="StrongPassword123!",
        )

        dup_user = self.client.post(
            "/api/auth/register/",
            {
                "username": "ALICE",
                "email": "other@example.com",
                "password": "StrongPassword123!",
            },
            format="json",
        )
        self.assertEqual(dup_user.status_code, 400)

        dup_email = self.client.post(
            "/api/auth/register/",
            {
                "username": "alice2",
                "email": "ALICE@EXAMPLE.COM",
                "password": "StrongPassword123!",
            },
            format="json",
        )
        self.assertEqual(dup_email.status_code, 400)

    def test_weak_password_rejected(self):
        res = self.client.post(
            "/api/auth/register/",
            {
                "username": "bob",
                "email": "bob@example.com",
                "password": "password",
            },
            format="json",
        )
        self.assertEqual(res.status_code, 400)
        self.assertIn("detail", res.data)

    def test_login_and_logout_session_lifecycle(self):
        register_user(
            username="bob",
            email="bob@example.com",
            password="StrongPassword123!",
        )

        bad_login = self.client.post(
            "/api/auth/login/",
            {"username": "bob", "password": "wrong"},
            format="json",
        )
        self.assertEqual(bad_login.status_code, 400)
        self.assertEqual(bad_login.data["detail"], "Invalid username or password.")

        good_login = self.client.post(
            "/api/auth/login/",
            {"username": "bob", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(good_login.status_code, 200)

        me = self.client.get("/api/auth/me/")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data["username"], "bob")

        logout_res = self.client.post("/api/auth/logout/")
        self.assertEqual(logout_res.status_code, 200)

        me_after = self.client.get("/api/auth/me/")
        self.assertEqual(me_after.status_code, 401)

    def test_anonymous_access_rejected_with_401(self):
        user = register_user(
            username="carol",
            email="carol@example.com",
            password="StrongPassword123!",
        )
        for url in [
            "/api/auth/me/",
            "/api/profile/",
            "/api/users/",
            f"/api/users/{user.id}/",
            f"/api/users/{user.id}/followers/",
            f"/api/users/{user.id}/following/",
        ]:
            res = self.client.get(url)
            self.assertEqual(res.status_code, 401)

    def test_csrf_enforced_for_session_authenticated_writes(self):
        register_user(
            username="csrfuser",
            email="csrf@example.com",
            password="StrongPassword123!",
        )
        csrf_client = APIClient(enforce_csrf_checks=True)
        csrf_res = csrf_client.get("/api/auth/csrf/")
        token = csrf_res.data["csrfToken"]

        login_res = csrf_client.post(
            "/api/auth/login/",
            {"username": "csrfuser", "password": "StrongPassword123!"},
            format="json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(login_res.status_code, 200)

        # Unsafe request without CSRF token must fail with 403
        blocked = csrf_client.patch(
            "/api/profile/",
            {"bio": "No CSRF"},
            format="json",
        )
        self.assertEqual(blocked.status_code, 403)

        # Refresh CSRF token after login rotation and succeed
        fresh_token = csrf_client.cookies["csrftoken"].value
        allowed = csrf_client.patch(
            "/api/profile/",
            {"bio": "Valid CSRF"},
            format="json",
            HTTP_X_CSRFTOKEN=fresh_token,
        )
        self.assertEqual(allowed.status_code, 200)
        self.assertEqual(allowed.data["bio"], "Valid CSRF")


class ProfileAndUserSearchTests(TestCase):
    def setUp(self):
        cache.clear()
        self.media_dir = tempfile.mkdtemp()
        self.addCleanup(lambda: shutil.rmtree(self.media_dir, ignore_errors=True))
        self.alice = register_user(
            username="alice",
            email="alice@example.com",
            password="StrongPassword123!",
        )
        self.bob = register_user(
            username="bob",
            email="bob@example.com",
            password="StrongPassword123!",
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.alice)

    def test_public_profile_does_not_expose_email_or_private_fields(self):
        res = self.client.get(f"/api/users/{self.bob.id}/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["username"], "bob")
        self.assertNotIn("email", res.data)
        self.assertNotIn("password", res.data)

    def test_user_can_update_only_own_profile_with_safe_avatar_and_url(self):
        with override_settings(MEDIA_ROOT=self.media_dir):
            res = self.client.patch(
                "/api/profile/",
                {
                    "display_name": "Alice Dev",
                    "bio": "Building ConnectSphere.",
                    "website": "https://connectsphere.example.com",
                    "location": "Bengaluru",
                    "avatar": build_png_file("me.png"),
                    "user": self.bob.id,  # Attempted tampering must be ignored
                },
                format="multipart",
            )
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.data["display_name"], "Alice Dev")
            self.assertEqual(res.data["location"], "Bengaluru")
            self.assertIsNotNone(res.data["avatar_url"])

            self.bob.profile.refresh_from_db()
            self.assertEqual(self.bob.profile.bio, "")

    def test_invalid_website_and_invalid_avatar_rejected(self):
        bad_url = self.client.patch(
            "/api/profile/",
            {"website": "javascript:alert(1)"},
            format="json",
        )
        self.assertEqual(bad_url.status_code, 400)

        bad_avatar = self.client.patch(
            "/api/profile/",
            {
                "avatar": SimpleUploadedFile(
                    "bad.png", b"not-an-image", content_type="image/png"
                )
            },
            format="multipart",
        )
        self.assertEqual(bad_avatar.status_code, 400)

    def test_search_users_and_followers_following_lists(self):
        Follow.objects.create(follower=self.alice, following=self.bob)

        search_res = self.client.get("/api/users/?q=bo")
        self.assertEqual(search_res.status_code, 200)
        self.assertEqual(search_res.data["count"], 1)
        self.assertEqual(search_res.data["results"][0]["username"], "bob")
        self.assertTrue(search_res.data["results"][0]["is_following"])
        self.assertNotIn("email", search_res.data["results"][0])

        followers_res = self.client.get(f"/api/users/{self.bob.id}/followers/")
        self.assertEqual(followers_res.status_code, 200)
        self.assertEqual([u["username"] for u in followers_res.data["results"]], ["alice"])

        following_res = self.client.get(f"/api/users/{self.alice.id}/following/")
        self.assertEqual(following_res.status_code, 200)
        self.assertEqual([u["username"] for u in following_res.data["results"]], ["bob"])

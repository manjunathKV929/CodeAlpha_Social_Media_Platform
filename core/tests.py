"""Tests for core pages, health check, image upload validation, and rate limiting."""

import io
import tempfile

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from rest_framework.test import APIClient

from accounts.services import register_user
from connectsphere.settings import _append_vercel_origins
from core.upload_validators import validate_and_sanitize_image

User = get_user_model()


def make_test_image_bytes(fmt="PNG", size=(64, 64), color=(37, 99, 235)) -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", size, color)
    img.save(buf, format=fmt)
    return buf.getvalue()


class CorePagesAndHealthTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = register_user(
            username="alice",
            email="alice@example.com",
            password="StrongPassword123!",
        )

    def test_health_check_returns_ok(self):
        response = self.client.get("/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_anonymous_user_redirected_from_protected_pages(self):
        for path in ["/", "/search/", "/profile/edit/", f"/users/{self.user.id}/", "/posts/1/"]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 302)
            self.assertIn("/login/", response["Location"])

    def test_authenticated_user_renders_pages_and_redirects_from_auth_pages(self):
        self.client.force_login(self.user)
        for path in ["/", "/search/", "/profile/edit/", f"/users/{self.user.id}/", "/posts/1/"]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200)

        for auth_path in ["/login/", "/register/"]:
            response = self.client.get(auth_path)
            self.assertEqual(response.status_code, 302)
            self.assertEqual(response["Location"], "/")


class UploadValidatorTests(TestCase):
    def test_valid_png_jpeg_webp_gif_accepted_with_uuid_filename(self):
        for fmt, mime, ext in [
            ("PNG", "image/png", ".png"),
            ("JPEG", "image/jpeg", ".jpg"),
            ("WEBP", "image/webp", ".webp"),
            ("GIF", "image/gif", ".gif"),
        ]:
            raw = make_test_image_bytes(fmt=fmt)
            uploaded = SimpleUploadedFile(f"../../evil{ext}", raw, content_type=mime)
            sanitized = validate_and_sanitize_image(uploaded)
            self.assertTrue(sanitized.name.endswith(ext))
            self.assertNotIn("evil", sanitized.name)
            self.assertNotIn("..", sanitized.name)

    def test_rejects_non_image_payload_disguised_as_png(self):
        fake = SimpleUploadedFile(
            "payload.png",
            b"<script>alert(1)</script>",
            content_type="image/png",
        )
        with self.assertRaises(ValidationError):
            validate_and_sanitize_image(fake)

    def test_rejects_corrupted_image_bytes(self):
        corrupted = SimpleUploadedFile(
            "broken.png",
            b"\x89PNG\r\n\x1a\nnot-valid-png-chunks",
            content_type="image/png",
        )
        with self.assertRaises(ValidationError):
            validate_and_sanitize_image(corrupted)

    @override_settings(MAX_UPLOAD_IMAGE_BYTES=100)
    def test_rejects_oversized_image(self):
        raw = make_test_image_bytes(fmt="PNG", size=(200, 200))
        uploaded = SimpleUploadedFile("big.png", raw, content_type="image/png")
        with self.assertRaises(ValidationError):
            validate_and_sanitize_image(uploaded)

    def test_rejects_unsupported_format_bmp(self):
        raw = make_test_image_bytes(fmt="BMP")
        uploaded = SimpleUploadedFile("test.bmp", raw, content_type="image/bmp")
        with self.assertRaises(ValidationError):
            validate_and_sanitize_image(uploaded)


@override_settings(
    MEDIA_ROOT=tempfile.mkdtemp(),
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
)
class RateLimitSecurityTests(TestCase):
    def setUp(self):
        cache.clear()
        register_user(
            username="ratelimituser",
            email="rl@example.com",
            password="StrongPassword123!",
        )

    def tearDown(self):
        cache.clear()

    def test_login_endpoint_throttles_excessive_attempts(self):
        client = APIClient()
        statuses = []
        for _ in range(12):
            res = client.post(
                "/api/auth/login/",
                {"username": "ratelimituser", "password": "WrongPassword!"},
                format="json",
            )
            statuses.append(res.status_code)
        self.assertIn(429, statuses)


class VercelConfigHelperTests(TestCase):
    def test_append_vercel_origins_adds_hosts_and_https_csrf_origins(self):
        hosts, origins = _append_vercel_origins(
            ["custom.example.com"],
            ["https://custom.example.com"],
            env={
                "VERCEL": "1",
                "VERCEL_URL": "connectsphere-abc.vercel.app",
                "VERCEL_PROJECT_PRODUCTION_URL": "connectsphere.vercel.app",
            },
        )
        self.assertEqual(
            hosts,
            [
                "custom.example.com",
                "connectsphere-abc.vercel.app",
                "connectsphere.vercel.app",
            ],
        )
        self.assertEqual(
            origins,
            [
                "https://custom.example.com",
                "https://connectsphere-abc.vercel.app",
                "https://connectsphere.vercel.app",
            ],
        )


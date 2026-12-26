"""Tests for posts, safe image uploads, comments, likes, follows, feed, and permissions."""

import io
import shutil
import tempfile

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from PIL import Image
from rest_framework.test import APIClient

from accounts.services import register_user
from social.models import Comment, Follow, Like, Post


def build_image_file(name="post.png", fmt="PNG", size=(80, 80)) -> SimpleUploadedFile:
    buf = io.BytesIO()
    Image.new("RGB", size, (37, 99, 235)).save(buf, format=fmt)
    return SimpleUploadedFile(name, buf.getvalue(), content_type=f"image/{fmt.lower()}")


class SocialFeaturesTests(TestCase):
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
        self.carol = register_user(
            username="carol",
            email="carol@example.com",
            password="StrongPassword123!",
        )

        self.alice_client = APIClient()
        self.alice_client.force_authenticate(user=self.alice)

        self.bob_client = APIClient()
        self.bob_client.force_authenticate(user=self.bob)

        self.anon_client = APIClient()

    def test_post_crud_upload_and_ownership_checks(self):
        with override_settings(MEDIA_ROOT=self.media_dir):
            # Anonymous rejected
            anon_res = self.anon_client.post("/api/posts/", {"content": "Hi"}, format="json")
            self.assertEqual(anon_res.status_code, 401)

            # Blank content rejected
            blank_res = self.alice_client.post("/api/posts/", {"content": "   "}, format="json")
            self.assertEqual(blank_res.status_code, 400)

            # Invalid image rejected
            bad_img_res = self.alice_client.post(
                "/api/posts/",
                {
                    "content": "Valid text",
                    "image": SimpleUploadedFile("bad.png", b"not-image", content_type="image/png"),
                },
                format="multipart",
            )
            self.assertEqual(bad_img_res.status_code, 400)

            # Valid post with image created; client-supplied author/likes_count ignored
            create_res = self.alice_client.post(
                "/api/posts/",
                {
                    "content": "Hello ConnectSphere!",
                    "image": build_image_file("hello.png"),
                    "author": self.bob.id,
                    "likes_count": 999,
                },
                format="multipart",
            )
            self.assertEqual(create_res.status_code, 201)
            post_id = create_res.data["id"]
            self.assertEqual(create_res.data["author"]["username"], "alice")
            self.assertEqual(create_res.data["likes_count"], 0)
            self.assertIsNotNone(create_res.data["image_url"])

            # Non-author cannot edit or delete
            bob_edit = self.bob_client.patch(
                f"/api/posts/{post_id}/",
                {"content": "Hacked"},
                format="json",
            )
            self.assertEqual(bob_edit.status_code, 403)

            bob_del = self.bob_client.delete(f"/api/posts/{post_id}/")
            self.assertEqual(bob_del.status_code, 403)

            # Author can edit and delete
            alice_edit = self.alice_client.patch(
                f"/api/posts/{post_id}/",
                {"content": "Edited ConnectSphere!", "remove_image": True},
                format="json",
            )
            self.assertEqual(alice_edit.status_code, 200)
            self.assertEqual(alice_edit.data["content"], "Edited ConnectSphere!")
            self.assertIsNone(alice_edit.data["image_url"])

            alice_del = self.alice_client.delete(f"/api/posts/{post_id}/")
            self.assertEqual(alice_del.status_code, 204)
            self.assertFalse(Post.objects.filter(pk=post_id).exists())

    def test_comments_lifecycle_and_ownership(self):
        post = Post.objects.create(author=self.alice, content="Alice post")

        # Blank comment rejected
        blank_res = self.bob_client.post(
            f"/api/posts/{post.id}/comments/",
            {"content": "   "},
            format="json",
        )
        self.assertEqual(blank_res.status_code, 400)

        # Bob comments on Alice's post
        create_res = self.bob_client.post(
            f"/api/posts/{post.id}/comments/",
            {"content": "Nice post!"},
            format="json",
        )
        self.assertEqual(create_res.status_code, 201)
        comment_id = create_res.data["id"]

        # List comments
        list_res = self.alice_client.get(f"/api/posts/{post.id}/comments/")
        self.assertEqual(list_res.status_code, 200)
        self.assertEqual(list_res.data["count"], 1)
        self.assertEqual(list_res.data["results"][0]["content"], "Nice post!")

        # Alice (even as post owner) cannot delete Bob's comment
        alice_del = self.alice_client.delete(f"/api/comments/{comment_id}/")
        self.assertEqual(alice_del.status_code, 403)

        # Bob deletes own comment
        bob_del = self.bob_client.delete(f"/api/comments/{comment_id}/")
        self.assertEqual(bob_del.status_code, 204)
        self.assertFalse(Comment.objects.filter(pk=comment_id).exists())

        # Commenting on missing/deleted post returns 404
        missing_res = self.bob_client.post(
            "/api/posts/999999/comments/",
            {"content": "Ghost post"},
            format="json",
        )
        self.assertEqual(missing_res.status_code, 404)

    def test_likes_uniqueness_and_unlike(self):
        post = Post.objects.create(author=self.alice, content="Likeable post")

        like1 = self.bob_client.post(f"/api/posts/{post.id}/like/")
        self.assertEqual(like1.status_code, 201)
        self.assertEqual(like1.data, {"liked": True, "likes_count": 1})

        # Repeated like does not duplicate
        like2 = self.bob_client.post(f"/api/posts/{post.id}/like/")
        self.assertEqual(like2.status_code, 200)
        self.assertEqual(like2.data, {"liked": True, "likes_count": 1})
        self.assertEqual(Like.objects.filter(post=post, user=self.bob).count(), 1)

        # Database UniqueConstraint enforces uniqueness directly
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Like.objects.create(post=post, user=self.bob)

        # Alice also likes; Bob unlikes -> only Bob's like removed
        self.alice_client.post(f"/api/posts/{post.id}/like/")
        unlike_res = self.bob_client.delete(f"/api/posts/{post.id}/like/")
        self.assertEqual(unlike_res.status_code, 200)
        self.assertEqual(unlike_res.data, {"liked": False, "likes_count": 1})
        self.assertTrue(Like.objects.filter(post=post, user=self.alice).exists())

    def test_follow_unfollow_duplicate_and_self_follow_prevention(self):
        # Self-follow rejected at API level
        self_res = self.alice_client.post(f"/api/users/{self.alice.id}/follow/")
        self.assertEqual(self_res.status_code, 400)

        # Self-follow rejected at DB CheckConstraint level
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Follow.objects.create(follower=self.alice, following=self.alice)

        # Follow Bob
        f1 = self.alice_client.post(f"/api/users/{self.bob.id}/follow/")
        self.assertEqual(f1.status_code, 201)
        self.assertTrue(f1.data["following"])
        self.assertEqual(f1.data["followers_count"], 1)

        # Duplicate follow does not create second row
        f2 = self.alice_client.post(f"/api/users/{self.bob.id}/follow/")
        self.assertEqual(f2.status_code, 200)
        self.assertEqual(Follow.objects.filter(follower=self.alice, following=self.bob).count(), 1)

        # Database UniqueConstraint enforces uniqueness directly
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Follow.objects.create(follower=self.alice, following=self.bob)

        # Unfollow Bob
        uf = self.alice_client.delete(f"/api/users/{self.bob.id}/follow/")
        self.assertEqual(uf.status_code, 200)
        self.assertFalse(uf.data["following"])
        self.assertEqual(uf.data["followers_count"], 0)

    def test_personalized_feed_filtering_and_pagination(self):
        # Alice follows Bob, does NOT follow Carol
        Follow.objects.create(follower=self.alice, following=self.bob)

        carol_post = Post.objects.create(author=self.carol, content="Carol secret update")
        bob_posts = [
            Post.objects.create(author=self.bob, content=f"Bob post {i}")
            for i in range(6)
        ]
        alice_posts = [
            Post.objects.create(author=self.alice, content=f"Alice post {i}")
            for i in range(6)
        ]

        page1 = self.alice_client.get("/api/posts/?page=1")
        self.assertEqual(page1.status_code, 200)
        self.assertEqual(page1.data["count"], 12)
        self.assertEqual(len(page1.data["results"]), 10)
        self.assertIsNotNone(page1.data["next"])

        page2 = self.alice_client.get("/api/posts/?page=2")
        self.assertEqual(page2.status_code, 200)
        self.assertEqual(len(page2.data["results"]), 2)
        self.assertIsNone(page2.data["next"])

        all_ids = {
            item["id"]
            for item in page1.data["results"] + page2.data["results"]
        }
        self.assertNotIn(carol_post.id, all_ids)
        for p in bob_posts + alice_posts:
            self.assertIn(p.id, all_ids)

        # Newest-first ordering verified
        self.assertEqual(page1.data["results"][0]["id"], alice_posts[-1].id)

        # Author filter works for Carol's profile
        carol_res = self.alice_client.get(f"/api/posts/?author={self.carol.id}")
        self.assertEqual(carol_res.status_code, 200)
        self.assertEqual([p["id"] for p in carol_res.data["results"]], [carol_post.id])

        # Invalid author filter returns 400
        bad_author = self.alice_client.get("/api/posts/?author=notanint")
        self.assertEqual(bad_author.status_code, 400)

    def test_csrf_enforced_for_social_mutations(self):
        csrf_client = APIClient(enforce_csrf_checks=True)
        csrf_client.get("/api/auth/csrf/")
        token = csrf_client.cookies["csrftoken"].value
        csrf_client.post(
            "/api/auth/login/",
            {"username": "alice", "password": "StrongPassword123!"},
            format="json",
            HTTP_X_CSRFTOKEN=token,
        )

        # Missing CSRF header -> 403
        no_csrf = csrf_client.post(
            "/api/posts/",
            {"content": "Blocked without CSRF"},
            format="json",
        )
        self.assertEqual(no_csrf.status_code, 403)

        # With valid CSRF header -> 201
        fresh_token = csrf_client.cookies["csrftoken"].value
        with_csrf = csrf_client.post(
            "/api/posts/",
            {"content": "Allowed with CSRF"},
            format="json",
            HTTP_X_CSRFTOKEN=fresh_token,
        )
        self.assertEqual(with_csrf.status_code, 201)

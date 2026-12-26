"""API views for posts, feed, comments, likes, and follows."""

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.db.models import Count, Exists, OuterRef, Q, Value
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsAuthorOrReadOnly
from social.models import Comment, Follow, Like, Post
from social.serializers import CommentSerializer, PostSerializer

User = get_user_model()


def annotate_post_queryset(queryset, viewer):
    """Annotate posts with derived like/comment counts and viewer like status."""
    qs = queryset.select_related("author", "author__profile").annotate(
        likes_count=Count("likes", distinct=True),
        comments_count=Count("comments", distinct=True),
    )
    if viewer and viewer.is_authenticated:
        qs = qs.annotate(
            is_liked=Exists(
                Like.objects.filter(post_id=OuterRef("pk"), user=viewer)
            )
        )
    else:
        qs = qs.annotate(is_liked=Value(False))
    return qs


class PostListCreateView(generics.ListCreateAPIView):
    """GET returns personalized feed (or author's posts via ?author=id); POST creates a post."""

    permission_classes = [IsAuthenticated]
    serializer_class = PostSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_throttles(self):
        if self.request.method == "POST":
            self.throttle_scope = "writes"
        else:
            self.throttle_scope = "user"
        return super().get_throttles()

    def get_queryset(self):
        user = self.request.user
        author_param = self.request.query_params.get("author")

        if author_param is not None and author_param != "":
            try:
                author_id = int(author_param)
            except (TypeError, ValueError) as exc:
                raise ValidationError({"author": "Invalid author ID."}) from exc
            get_object_or_404(User, pk=author_id, is_active=True)
            base_qs = Post.objects.filter(author_id=author_id)
        else:
            followed_ids = Follow.objects.filter(follower=user).values("following_id")
            base_qs = Post.objects.filter(
                Q(author=user) | Q(author_id__in=followed_ids)
            )

        return annotate_post_queryset(base_qs, user).order_by("-created_at", "-id")

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        post = serializer.save(author=request.user)
        annotated = annotate_post_queryset(
            Post.objects.filter(pk=post.pk), request.user
        ).get()
        output = self.get_serializer(annotated)
        return Response(output.data, status=status.HTTP_201_CREATED)


class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update (author only), or delete (author only) a post."""

    permission_classes = [IsAuthenticated, IsAuthorOrReadOnly]
    serializer_class = PostSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_throttles(self):
        if self.request.method in ("PATCH", "DELETE"):
            self.throttle_scope = "writes"
        else:
            self.throttle_scope = "user"
        return super().get_throttles()

    def get_queryset(self):
        return annotate_post_queryset(Post.objects.all(), self.request.user)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", True)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        annotated = annotate_post_queryset(
            Post.objects.filter(pk=instance.pk), request.user
        ).get()
        return Response(self.get_serializer(annotated).data, status=status.HTTP_200_OK)


class PostCommentListCreateView(generics.ListCreateAPIView):
    """List paginated comments on a post, or add a new comment."""

    permission_classes = [IsAuthenticated]
    serializer_class = CommentSerializer

    def get_throttles(self):
        if self.request.method == "POST":
            self.throttle_scope = "writes"
        else:
            self.throttle_scope = "user"
        return super().get_throttles()

    def _get_post(self) -> Post:
        return get_object_or_404(Post, pk=self.kwargs["post_id"])

    def get_queryset(self):
        post = self._get_post()
        return (
            Comment.objects.filter(post=post)
            .select_related("author", "author__profile")
            .order_by("created_at", "id")
        )

    def perform_create(self, serializer):
        post = self._get_post()
        serializer.save(post=post, author=self.request.user)


class CommentDeleteView(generics.DestroyAPIView):
    """Delete a comment (comment author only)."""

    permission_classes = [IsAuthenticated, IsAuthorOrReadOnly]
    queryset = Comment.objects.select_related("author", "post")
    throttle_scope = "writes"


class PostLikeView(APIView):
    """Create (POST) or remove (DELETE) a user's like on a post."""

    permission_classes = [IsAuthenticated]
    throttle_scope = "writes"

    def post(self, request, post_id: int):
        post = get_object_or_404(Post, pk=post_id)
        created = False
        try:
            with transaction.atomic():
                _, created = Like.objects.get_or_create(
                    user=request.user,
                    post=post,
                )
        except IntegrityError:
            created = False

        likes_count = Like.objects.filter(post=post).count()
        return Response(
            {"liked": True, "likes_count": likes_count},
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def delete(self, request, post_id: int):
        post = get_object_or_404(Post, pk=post_id)
        with transaction.atomic():
            Like.objects.filter(user=request.user, post=post).delete()
        likes_count = Like.objects.filter(post=post).count()
        return Response(
            {"liked": False, "likes_count": likes_count},
            status=status.HTTP_200_OK,
        )


class UserFollowView(APIView):
    """Follow (POST) or unfollow (DELETE) another active user."""

    permission_classes = [IsAuthenticated]
    throttle_scope = "writes"

    def post(self, request, user_id: int):
        target = get_object_or_404(User, pk=user_id, is_active=True)
        if target.id == request.user.id:
            return Response(
                {"detail": "You cannot follow yourself."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        created = False
        try:
            with transaction.atomic():
                _, created = Follow.objects.get_or_create(
                    follower=request.user,
                    following=target,
                )
        except IntegrityError:
            created = False

        followers_count = Follow.objects.filter(following=target).count()
        following_count = Follow.objects.filter(follower=target).count()
        return Response(
            {
                "following": True,
                "followers_count": followers_count,
                "following_count": following_count,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def delete(self, request, user_id: int):
        target = get_object_or_404(User, pk=user_id, is_active=True)
        with transaction.atomic():
            Follow.objects.filter(follower=request.user, following=target).delete()

        followers_count = Follow.objects.filter(following=target).count()
        following_count = Follow.objects.filter(follower=target).count()
        return Response(
            {
                "following": False,
                "followers_count": followers_count,
                "following_count": following_count,
            },
            status=status.HTTP_200_OK,
        )

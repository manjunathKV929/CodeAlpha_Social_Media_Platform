"""URL routes for posts, comments, likes, and follows."""

from django.urls import path

from social.views import (
    CommentDeleteView,
    PostCommentListCreateView,
    PostDetailView,
    PostLikeView,
    PostListCreateView,
    UserFollowView,
)

app_name = "social"

urlpatterns = [
    path("posts/", PostListCreateView.as_view(), name="post-list-create"),
    path("posts/<int:pk>/", PostDetailView.as_view(), name="post-detail"),
    path(
        "posts/<int:post_id>/comments/",
        PostCommentListCreateView.as_view(),
        name="post-comments",
    ),
    path(
        "comments/<int:pk>/",
        CommentDeleteView.as_view(),
        name="comment-delete",
    ),
    path("posts/<int:post_id>/like/", PostLikeView.as_view(), name="post-like"),
    path("users/<int:user_id>/follow/", UserFollowView.as_view(), name="user-follow"),
]

"""Frontend page URLs and health check."""

from django.urls import path

from core.views import (
    edit_profile_page,
    feed_page,
    health_check,
    login_page,
    post_detail_page,
    profile_page,
    register_page,
    search_page,
)

app_name = "core"

urlpatterns = [
    path("health/", health_check, name="health"),
    path("", feed_page, name="feed"),
    path("login/", login_page, name="login"),
    path("register/", register_page, name="register"),
    path("search/", search_page, name="search"),
    path("profile/edit/", edit_profile_page, name="edit-profile"),
    path("users/<int:user_id>/", profile_page, name="profile"),
    path("posts/<int:post_id>/", post_detail_page, name="post-detail"),
]

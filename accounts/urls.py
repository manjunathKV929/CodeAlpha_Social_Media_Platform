"""URL routes for authentication, user search, and profiles."""

from django.urls import path

from accounts.views import (
    CsrfTokenView,
    CurrentUserView,
    LoginView,
    LogoutView,
    ProfileUpdateView,
    PublicProfileDetailView,
    RegisterView,
    UserFollowersListView,
    UserFollowingListView,
    UserSearchListView,
)

app_name = "accounts"

urlpatterns = [
    path("auth/csrf/", CsrfTokenView.as_view(), name="auth-csrf"),
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/me/", CurrentUserView.as_view(), name="auth-me"),
    path("profile/", ProfileUpdateView.as_view(), name="profile-update"),
    path("users/", UserSearchListView.as_view(), name="user-search"),
    path("users/<int:user_id>/", PublicProfileDetailView.as_view(), name="user-detail"),
    path(
        "users/<int:user_id>/followers/",
        UserFollowersListView.as_view(),
        name="user-followers",
    ),
    path(
        "users/<int:user_id>/following/",
        UserFollowingListView.as_view(),
        name="user-following",
    ),
]

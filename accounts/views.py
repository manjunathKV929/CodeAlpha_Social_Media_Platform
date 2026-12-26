"""API views for authentication, user search, public profiles, and relationship lists."""

import logging

from django.contrib.auth import authenticate, get_user_model, login, logout
from django.db.models import Count, Exists, OuterRef, Value
from django.middleware.csrf import get_token, rotate_token
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.serializers import (
    AuthUserSerializer,
    LoginSerializer,
    ProfileUpdateSerializer,
    PublicProfileDetailSerializer,
    PublicUserSummarySerializer,
    RegisterSerializer,
)
from accounts.services import ensure_profile, register_user
from social.models import Follow

logger = logging.getLogger("connectsphere")
User = get_user_model()


def annotate_user_queryset(queryset, viewer):
    """Annotate user queryset with derived social counts and follow status."""
    qs = queryset.select_related("profile").annotate(
        followers_count=Count("follower_relationships", distinct=True),
        following_count=Count("following_relationships", distinct=True),
        posts_count=Count("posts", distinct=True),
    )
    if viewer and viewer.is_authenticated:
        qs = qs.annotate(
            is_following=Exists(
                Follow.objects.filter(follower=viewer, following_id=OuterRef("pk"))
            )
        )
    else:
        qs = qs.annotate(is_following=Value(False))
    return qs


class CsrfTokenView(APIView):
    """Issue/return a CSRF token cookie for browser clients."""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"csrfToken": get_token(request)}, status=status.HTTP_200_OK)


class RegisterView(APIView):
    """Register a new user account and start an authenticated session."""

    permission_classes = [AllowAny]
    throttle_scope = "register"

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = register_user(**serializer.validated_data)
        login(request, user)
        rotate_token(request)
        annotated = annotate_user_queryset(User.objects.filter(pk=user.pk), user).get()
        return Response(
            AuthUserSerializer(annotated, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """Authenticate an existing user and establish a session."""

    permission_classes = [AllowAny]
    throttle_scope = "login"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]

        user = authenticate(request, username=username, password=password)
        if user is None or not user.is_active:
            logger.warning("Failed login attempt for username=%s", username)
            return Response(
                {"detail": "Invalid username or password."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ensure_profile(user)
        login(request, user)
        rotate_token(request)
        annotated = annotate_user_queryset(User.objects.filter(pk=user.pk), user).get()
        return Response(
            AuthUserSerializer(annotated, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    """Invalidate the current user session."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({"detail": "Logged out successfully."}, status=status.HTTP_200_OK)


class CurrentUserView(APIView):
    """Return the authenticated user's own account and profile summary."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        ensure_profile(request.user)
        annotated = annotate_user_queryset(
            User.objects.filter(pk=request.user.pk), request.user
        ).get()
        return Response(
            AuthUserSerializer(annotated, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )


class ProfileUpdateView(APIView):
    """Update the authenticated user's own profile (never another user's)."""

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    throttle_scope = "writes"

    def patch(self, request):
        profile = ensure_profile(request.user)
        serializer = ProfileUpdateSerializer(
            profile, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        annotated = annotate_user_queryset(
            User.objects.filter(pk=request.user.pk), request.user
        ).get()
        return Response(
            PublicProfileDetailSerializer(annotated, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )


class UserSearchListView(generics.ListAPIView):
    """Search active users by username (paginated, public fields only)."""

    permission_classes = [IsAuthenticated]
    serializer_class = PublicUserSummarySerializer

    def get_queryset(self):
        query = self.request.query_params.get("q", "").strip()
        qs = User.objects.filter(is_active=True).order_by("username", "id")
        if query:
            qs = qs.filter(username__icontains=query)
        return annotate_user_queryset(qs, self.request.user)


class PublicProfileDetailView(APIView):
    """Retrieve a user's public profile by ID."""

    permission_classes = [IsAuthenticated]

    def get(self, request, user_id: int):
        target = get_object_or_404(
            annotate_user_queryset(User.objects.filter(is_active=True), request.user),
            pk=user_id,
        )
        return Response(
            PublicProfileDetailSerializer(target, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )


class UserFollowersListView(generics.ListAPIView):
    """List accounts following the given user (paginated)."""

    permission_classes = [IsAuthenticated]
    serializer_class = PublicUserSummarySerializer

    def get_queryset(self):
        target = get_object_or_404(User, pk=self.kwargs["user_id"], is_active=True)
        qs = User.objects.filter(
            is_active=True,
            following_relationships__following=target,
        ).order_by("-following_relationships__created_at", "-id")
        return annotate_user_queryset(qs, self.request.user)


class UserFollowingListView(generics.ListAPIView):
    """List accounts followed by the given user (paginated)."""

    permission_classes = [IsAuthenticated]
    serializer_class = PublicUserSummarySerializer

    def get_queryset(self):
        target = get_object_or_404(User, pk=self.kwargs["user_id"], is_active=True)
        qs = User.objects.filter(
            is_active=True,
            follower_relationships__follower=target,
        ).order_by("-follower_relationships__created_at", "-id")
        return annotate_user_queryset(qs, self.request.user)

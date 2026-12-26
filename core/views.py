"""Page template views and health check endpoint."""

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie

User = get_user_model()


def health_check(request):
    """Lightweight readiness/health check verifying database connectivity."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
    return JsonResponse({"status": "ok"})


@ensure_csrf_cookie
def login_page(request):
    if request.user.is_authenticated:
        return redirect("core:feed")
    return render(request, "core/login.html")


@ensure_csrf_cookie
def register_page(request):
    if request.user.is_authenticated:
        return redirect("core:feed")
    return render(request, "core/register.html")


@login_required
@ensure_csrf_cookie
def feed_page(request):
    return render(request, "core/feed.html")


@login_required
@ensure_csrf_cookie
def search_page(request):
    return render(request, "core/search.html")


@login_required
@ensure_csrf_cookie
def profile_page(request, user_id: int):
    target_user = get_object_or_404(User, pk=user_id, is_active=True)
    return render(
        request,
        "core/profile.html",
        {"target_user_id": target_user.id, "target_username": target_user.username},
    )


@login_required
@ensure_csrf_cookie
def edit_profile_page(request):
    return render(request, "core/edit_profile.html")


@login_required
@ensure_csrf_cookie
def post_detail_page(request, post_id: int):
    return render(request, "core/post_detail.html", {"post_id": post_id})

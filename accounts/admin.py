"""Admin registrations for accounts app."""

from django.contrib import admin

from accounts.models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "display_name", "location", "created_at", "updated_at")
    search_fields = ("user__username", "display_name", "location")
    raw_id_fields = ("user",)

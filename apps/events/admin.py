from django.contrib import admin

from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "organizer", "starts_at", "available_tickets", "is_cancelled")
    list_filter = ("is_cancelled", "category", "starts_at")
    search_fields = ("title", "description", "location", "category")
    date_hierarchy = "starts_at"

from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "reference",
        "client",
        "service_name",
        "agent",
        "scheduled_for",
        "status",
        "price",
    )
    list_filter = ("status", "scheduled_for", "agent")
    search_fields = ("reference", "client__username", "client__email", "service_name")
    readonly_fields = ("reference", "created_at", "updated_at", "service_name", "agent_name")
    date_hierarchy = "scheduled_for"
    autocomplete_fields = ("client", "agent")

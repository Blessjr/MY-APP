from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Activity, Availability, TimeOff, User


class AvailabilityInline(admin.TabularInline):
    model = Availability
    extra = 1


class TimeOffInline(admin.TabularInline):
    model = TimeOff
    extra = 0


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "display_name", "role", "email", "is_active", "is_staff")
    list_filter = ("role", "is_active", "is_staff", "services")
    search_fields = ("username", "first_name", "last_name", "email", "phone")
    filter_horizontal = ("services", "groups", "user_permissions")
    inlines = [AvailabilityInline, TimeOffInline]

    fieldsets = BaseUserAdmin.fieldsets + (
        ("Company role", {"fields": ("role", "phone", "avatar", "bio", "services")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("Company role", {"fields": ("role", "phone", "services")}),
    )


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "kind", "message", "booking")
    list_filter = ("kind", "created_at", "user")
    search_fields = ("message", "user__username")
    readonly_fields = ("created_at",)


@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    list_display = ("agent", "weekday", "start_time", "end_time", "is_active")
    list_filter = ("weekday", "is_active", "agent")
    list_editable = ("is_active",)


@admin.register(TimeOff)
class TimeOffAdmin(admin.ModelAdmin):
    list_display = ("agent", "start_date", "end_date", "reason")
    list_filter = ("agent",)

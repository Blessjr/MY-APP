from django.contrib import admin

from .models import Enquiry


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "service", "source", "is_handled", "created_at")
    list_filter = ("is_handled", "source", "created_at")
    search_fields = ("name", "email", "phone", "message")
    readonly_fields = ("name", "email", "phone", "service", "message", "source", "created_at")
    list_editable = ("is_handled",)

    def has_add_permission(self, request):
        return False

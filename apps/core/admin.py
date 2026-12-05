from django.contrib import admin

from .models import Highlight


@admin.register(Highlight)
class HighlightAdmin(admin.ModelAdmin):
    list_display = ("title", "description", "order", "is_active")
    list_editable = ("order", "is_active")
    search_fields = ("title", "description")

from django.contrib import admin
from django.utils.html import format_html

from .models import Contact, Location, SiteSettings


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    save_on_top = True
    readonly_fields = ("logo_preview", "favicon_preview", "og_image_preview")
    fieldsets = (
        (
            "Identity",
            {"fields": ("business_name", "tagline", "motto", "short_description")},
        ),
        (
            "Logo & images",
            {
                "fields": (
                    "logo",
                    "logo_preview",
                    "favicon",
                    "favicon_preview",
                    "og_image",
                    "og_image_preview",
                ),
                "description": "Upload a logo (SVG, PNG or JPG) to replace the text wordmark "
                "everywhere on the site. Square images work best for the favicon.",
            },
        ),
        (
            "Brand colours",
            {
                "fields": (
                    "primary_color",
                    "accent_color",
                    "surface_color",
                    "text_color",
                    "currency",
                )
            },
        ),
        ("Social", {"fields": ("facebook_url", "instagram_url", "twitter_url", "linkedin_url", "tiktok_url")}),
        ("Other", {"fields": ("opening_hours",)}),
    )

    @staticmethod
    def _preview(image, label: str):
        if not image:
            return "No image uploaded yet."
        return format_html(
            '<img src="{}" alt="{}" style="max-height:110px;max-width:260px;'
            'border-radius:8px;border:1px solid #d6d3d1;padding:6px;background:#fff" />',
            image.url,
            label,
        )

    @admin.display(description="Logo preview")
    def logo_preview(self, obj):
        return self._preview(obj.logo, "Current logo")

    @admin.display(description="Favicon preview")
    def favicon_preview(self, obj):
        return self._preview(obj.favicon, "Current favicon")

    @admin.display(description="Social image preview")
    def og_image_preview(self, obj):
        return self._preview(obj.og_image, "Current social image")

    def has_add_permission(self, request):
        # Singleton: never allow a second row.
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("kind", "value", "label", "is_active", "order")
    list_editable = ("is_active", "order")
    list_filter = ("kind", "is_active")
    search_fields = ("value", "label")


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("__str__", "city", "country", "is_active", "order")
    list_editable = ("is_active", "order")
    list_filter = ("is_active", "country")
    search_fields = ("address", "city", "country", "label")

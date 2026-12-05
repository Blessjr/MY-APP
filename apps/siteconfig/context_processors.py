from apps.services.models import Service

from .models import Contact, Location, SiteSettings


def site_settings(request):
    """Expose branding, contacts, locations and footer services to every template."""
    return {
        "company": SiteSettings.load(),
        "contacts": Contact.objects.filter(is_active=True),
        "locations": Location.objects.filter(is_active=True),
        "footer_services": Service.objects.filter(is_active=True)[:6],
    }

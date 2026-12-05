from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render

from apps.accounts.models import User
from apps.services.models import Service

from .models import Highlight


def home(request):
    active_services = Service.objects.filter(is_active=True)
    context = {
        "featured_services": active_services.filter(is_featured=True)[:6],
        "all_services": active_services[:8],
        "highlights": Highlight.objects.filter(is_active=True),
        "service_count": active_services.count(),
        "agent_count": User.objects.filter(
            role__in=[User.Role.AGENT, User.Role.OWNER], is_active=True
        ).count(),
    }
    return render(request, "pages/home.html", context)


def about(request):
    context = {
        "highlights": Highlight.objects.filter(is_active=True),
    }
    return render(request, "pages/about.html", context)


def robots_txt(request):
    """Serve /robots.txt pointing at the sitemap."""
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        f"Sitemap: {settings.SITE_URL.rstrip('/')}/sitemap.xml",
        "",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")

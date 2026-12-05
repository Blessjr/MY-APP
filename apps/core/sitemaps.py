from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.services.models import Service


class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = "monthly"

    def items(self):
        return ["core:home", "core:about", "services:list", "enquiries:contact"]

    def location(self, item):
        return reverse(item)


class ServiceSitemap(Sitemap):
    priority = 0.7
    changefreq = "monthly"

    def items(self):
        return Service.objects.filter(is_active=True)


SITEMAPS = {
    "static": StaticViewSitemap,
    "services": ServiceSitemap,
}

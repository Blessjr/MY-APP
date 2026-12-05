from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from apps.core.sitemaps import SITEMAPS

admin.site.site_header = "NOVENTIQ Technologies — Admin"
admin.site.site_title = "NOVENTIQ Admin"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("bookings/", include("apps.bookings.urls")),
    path("api/", include("apps.api.urls")),
    path("", include("apps.core.urls")),
    path("services/", include("apps.services.urls")),
    path("", include("apps.enquiries.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="django.contrib.sitemaps.views.sitemap"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

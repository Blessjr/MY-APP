from django.test import TestCase

from apps.services.models import Service


class HomeFeaturedTests(TestCase):
    def test_featured_service_renders_on_home(self):
        Service.objects.create(
            title="F1", slug="f1", summary="s", is_featured=True, is_active=True
        )
        response = self.client.get("/")
        self.assertContains(response, "F1")

    def test_home_still_shows_services_when_none_featured(self):
        Service.objects.create(title="N1", slug="n1", summary="s", is_active=True)
        response = self.client.get("/")
        self.assertContains(response, "N1")

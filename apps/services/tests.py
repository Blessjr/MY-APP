from django.test import TestCase

from apps.services.models import Service


class ServiceCurrencyTests(TestCase):
    def test_list_shows_currency_with_price(self):
        service = Service.objects.create(
            title="T1", slug="t1", summary="s", price_from=5000
        )
        response = self.client.get("/services/")
        self.assertContains(response, f"FCFA {service.price_from}")

    def test_detail_shows_currency_with_price(self):
        service = Service.objects.create(
            title="T2", slug="t2", summary="s", price_from=7500
        )
        response = self.client.get(f"/services/{service.slug}/")
        self.assertContains(response, f"FCFA {service.price_from}")

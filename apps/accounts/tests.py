from datetime import timedelta

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from apps.bookings.models import Booking

from . import analytics
from .models import User


class ConcurrentLoginTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_superuser(
            username="site-owner",
            email="owner@example.com",
            password="Owner-pass-12345",
        )
        cls.agent = User.objects.create_user(
            username="site-agent",
            email="agent@example.com",
            password="Agent-pass-12345",
            role=User.Role.AGENT,
        )
        cls.client_user = User.objects.create_user(
            username="site-client",
            email="client@example.com",
            password="Client-pass-12345",
            role=User.Role.CLIENT,
        )

    def test_roles_keep_independent_sessions_when_logged_in_together(self):
        accounts = (
            (self.owner, "Owner-pass-12345", "accounts:owner_dashboard"),
            (self.agent, "Agent-pass-12345", "accounts:agent_dashboard"),
            (self.client_user, "Client-pass-12345", "accounts:client_dashboard"),
        )
        clients = []

        for user, password, dashboard in accounts:
            with self.subTest(role=user.role):
                client = Client()
                response = client.post(
                    reverse("accounts:login"),
                    {"username": user.username, "password": password},
                )
                self.assertRedirects(
                    response,
                    reverse("accounts:dashboard"),
                    fetch_redirect_response=False,
                )
                clients.append((client, user, dashboard))

        session_keys = {client.session.session_key for client, _, _ in clients}
        self.assertEqual(len(session_keys), len(accounts))

        for client, user, dashboard in clients:
            with self.subTest(dashboard=dashboard):
                response = client.get(reverse("accounts:dashboard"))
                self.assertRedirects(
                    response,
                    reverse(dashboard),
                    fetch_redirect_response=False,
                )

                if user.is_owner:
                    self.assertEqual(client.get("/admin/").status_code, 200)

        clients[0][0].post(reverse("accounts:logout"))

        for client, user, _ in clients[1:]:
            with self.subTest(user=user.username):
                dashboard = (
                    "accounts:agent_dashboard"
                    if user.is_agent
                    else "accounts:client_dashboard"
                )
                response = client.get(reverse(dashboard))
                self.assertEqual(response.status_code, 200)


class AnalyticsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.client_user = User.objects.create_user(
            username="chart-client",
            email="chart-client@example.com",
            password="Client-pass-12345",
            role=User.Role.CLIENT,
        )
        cls.agent = User.objects.create_user(
            username="chart-agent",
            email="chart-agent@example.com",
            password="Agent-pass-12345",
            role=User.Role.AGENT,
        )
        cls.owner = User.objects.create_superuser(
            username="chart-owner",
            email="chart-owner@example.com",
            password="Owner-pass-12345",
        )
        now = timezone.now()
        Booking.objects.create(
            client=cls.client_user,
            agent=cls.agent,
            scheduled_for=now,
            status=Booking.Status.COMPLETED,
            price=100,
        )
        Booking.objects.create(
            client=cls.client_user,
            agent=cls.agent,
            scheduled_for=now - timedelta(days=3),
            status=Booking.Status.PENDING,
            price=50,
        )
        Booking.objects.create(
            client=cls.client_user,
            scheduled_for=now - timedelta(days=1),
            status=Booking.Status.CANCELLED,
            price=25,
        )

    def test_daily_series_includes_empty_days(self):
        bars = analytics.daily_series(Booking.objects.all(), days=14)
        self.assertEqual(len(bars), 14)
        self.assertEqual(sum(bar["value"] for bar in bars), 3)
        self.assertEqual(max(bar["pct"] for bar in bars), 100)

    def test_status_breakdown_builds_donut(self):
        chart = analytics.status_breakdown(Booking.objects.all())
        self.assertEqual(chart["total"], 3)
        self.assertEqual(len(chart["segments"]), 3)
        self.assertIn("conic-gradient", chart["conic"])

    def test_empty_queryset_is_safe(self):
        empty = Booking.objects.none()
        bars = analytics.daily_series(empty)
        self.assertTrue(all(bar["value"] == 0 for bar in bars))
        chart = analytics.status_breakdown(empty)
        self.assertEqual(chart["total"], 0)
        self.assertEqual(chart["conic"], "")
        self.assertEqual(analytics.rank_rows(empty), [])
        self.assertEqual(analytics.completed_rate(empty), 0)

    def test_agent_dashboard_renders_analytics(self):
        self.client.force_login(self.agent)
        response = self.client.get(reverse("accounts:agent_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Status mix")
        self.assertContains(response, "conic-gradient")
        self.assertContains(response, "Top services")

    def test_owner_reports_renders_analytics(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse("accounts:owner_reports"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bookings by agent")
        self.assertContains(response, "Status mix")

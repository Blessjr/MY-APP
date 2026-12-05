from django.test import Client, TestCase
from django.urls import reverse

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

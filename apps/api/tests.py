from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import Activity, User


class ActivityApiTests(APITestCase):
    def setUp(self):
        self.agent = User.objects.create_user(
            username="agent-activity",
            password="test-pass-123",
            role=User.Role.AGENT,
        )

    def test_agent_can_add_note_to_own_activity_log(self):
        self.client.force_authenticate(self.agent)
        url = reverse("api:activity-list")

        response = self.client.post(url, {"message": "Called the client back."})

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        note = Activity.objects.get(user=self.agent)
        self.assertEqual(note.kind, Activity.Kind.NOTE)
        self.assertEqual(note.message, "Called the client back.")

    def test_clients_cannot_write_to_activity_log(self):
        client = User.objects.create_user(
            username="client-activity",
            password="test-pass-123",
            role=User.Role.CLIENT,
        )
        self.client.force_authenticate(client)

        response = self.client.post(
            reverse("api:activity-list"), {"message": "Not allowed"}
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(Activity.objects.filter(user=client).exists())

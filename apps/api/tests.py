from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import Activity, TimeOff, User
from apps.bookings.models import Booking
from apps.core.models import Highlight
from apps.enquiries.models import Enquiry
from apps.services.models import Service
from apps.siteconfig.models import Contact, Location, SiteSettings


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


class SharedProductApiTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="api-owner",
            password="test-pass-123",
            role=User.Role.OWNER,
        )
        self.agent = User.objects.create_user(
            username="api-agent",
            password="test-pass-123",
            role=User.Role.AGENT,
        )
        self.client_user = User.objects.create_user(
            username="api-client",
            password="test-pass-123",
            role=User.Role.CLIENT,
        )
        self.service = Service.objects.create(
            title="Web services",
            slug="web-services",
            summary="Digital services",
        )

    def test_public_site_endpoint_exposes_active_site_content(self):
        settings = SiteSettings.load()
        settings.business_name = "Shared Product"
        settings.currency = "USD"
        settings.save()
        Contact.objects.create(
            kind=Contact.Kind.WHATSAPP,
            value="+1 202 555 0100",
            label="Sales",
        )
        Location.objects.create(
            address="100 Main Street",
            city="Douala",
            country="Cameroon",
        )
        Highlight.objects.create(title="Trusted", is_active=True)
        Highlight.objects.create(title="Hidden", is_active=False)

        response = self.client.get("/api/site/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["business_name"], "Shared Product")
        self.assertEqual(response.data["currency"], "USD")
        self.assertTrue(response.data["hero_image"].endswith("/static/img/flyer.jpeg"))
        self.assertEqual(response.data["contacts"][0]["label"], "Sales")
        self.assertIn("wa.me/", response.data["contacts"][0]["link"])
        self.assertEqual(response.data["locations"][0]["single_line"], "100 Main Street – Douala – Cameroon")
        self.assertEqual([item["title"] for item in response.data["highlights"]], ["Trusted"])

    def test_public_enquiry_endpoint_persists_validated_contact_details(self):
        response = self.client.post(
            "/api/enquiries/",
            {
                "name": "A Client",
                "email": "CLIENT@EXAMPLE.COM",
                "phone": "+237600000000",
                "service": "Web services",
                "message": "Please contact me.",
                "source": Enquiry.Source.SERVICE,
            },
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        enquiry = Enquiry.objects.get()
        self.assertEqual(enquiry.email, "client@example.com")
        self.assertEqual(enquiry.source, Enquiry.Source.SERVICE)

    def test_public_enquiry_rejects_invalid_email_and_source(self):
        payload = {
            "name": "A Client",
            "email": "not-an-email",
            "message": "Please contact me.",
        }

        response = self.client.post("/api/enquiries/", payload)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        payload["email"] = "client@example.com"
        payload["source"] = "unknown"
        response = self.client.post("/api/enquiries/", payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Enquiry.objects.exists())

    def test_public_services_include_homepage_featured_flag(self):
        self.service.is_featured = True
        self.service.save(update_fields=["is_featured"])

        response = self.client.get("/api/services/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.data
        services = data.get("results", data) if isinstance(data, dict) else data
        featured = next(row for row in services if row["id"] == self.service.pk)
        self.assertTrue(featured["is_featured"])

    def test_profile_patch_updates_only_the_authenticated_user(self):
        self.client.force_authenticate(self.client_user)

        response = self.client.patch(
            "/api/me/",
            {
                "first_name": "Client",
                "email": "CLIENT@EXAMPLE.COM",
                "role": User.Role.OWNER,
                "username": "changed",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.client_user.refresh_from_db()
        self.assertEqual(self.client_user.first_name, "Client")
        self.assertEqual(self.client_user.email, "client@example.com")
        self.assertEqual(self.client_user.role, User.Role.CLIENT)
        self.assertEqual(self.client_user.username, "api-client")

    def test_api_registration_uses_django_password_validators(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "simple-password",
                "email": "simple@example.com",
                "password": "password123",
                "password2": "password123",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(User.objects.filter(username="simple-password").exists())

    def test_owner_can_create_update_and_deactivate_agents_via_api(self):
        self.client.force_authenticate(self.owner)
        response = self.client.post(
            "/api/owner/agents/",
            {
                "username": "managed-agent",
                "first_name": "Managed",
                "email": "managed@example.com",
                "services": [self.service.pk],
                "password": "Secure-agent-4490!",
                "password2": "Secure-agent-4490!",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        managed = User.objects.get(username="managed-agent")
        self.assertEqual(managed.role, User.Role.AGENT)
        self.assertEqual(list(managed.services.all()), [self.service])

        response = self.client.patch(
            reverse("api:owner_agent_detail", args=[managed.pk]),
            {"is_active": False, "phone": "+237600000000"},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        managed.refresh_from_db()
        self.assertFalse(managed.is_active)
        self.assertEqual(managed.phone, "+237600000000")

        response = self.client.get("/api/owner/agents/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn(managed.pk, [row["id"] for row in response.data])

    def test_agent_cannot_use_owner_agent_management_endpoints(self):
        self.client.force_authenticate(self.agent)

        response = self.client.post("/api/owner/agents/", {})

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_owner_can_manage_another_agents_time_off(self):
        self.client.force_authenticate(self.owner)
        url = f"/api/agent/time-off/?agent={self.agent.pk}"

        created = self.client.post(
            url,
            {
                "start_date": "2027-01-03",
                "end_date": "2027-01-05",
                "reason": "Leave",
            },
        )

        self.assertEqual(created.status_code, status.HTTP_201_CREATED, created.data)
        entry = TimeOff.objects.get()
        self.assertEqual(entry.agent, self.agent)
        self.assertEqual(self.client.get(url).data[0]["id"], entry.pk)

    def test_owner_cannot_assign_schedule_or_time_off_to_a_client(self):
        self.client.force_authenticate(self.owner)

        schedule = self.client.get(
            f"/api/agent/schedule/?agent={self.client_user.pk}"
        )
        time_off = self.client.post(
            f"/api/agent/time-off/?agent={self.client_user.pk}",
            {
                "start_date": "2027-01-03",
                "end_date": "2027-01-05",
            },
        )

        self.assertEqual(schedule.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(time_off.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(TimeOff.objects.exists())

    def test_agent_cannot_target_another_users_time_off(self):
        TimeOff.objects.create(
            agent=self.owner,
            start_date="2027-01-03",
            end_date="2027-01-05",
        )
        self.client.force_authenticate(self.agent)

        response = self.client.get(f"/api/agent/time-off/?agent={self.owner.pk}")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_owner_reports_reject_invalid_dates_and_status(self):
        self.client.force_authenticate(self.owner)

        invalid_date = self.client.get("/api/owner/reports/?from=not-a-date")
        invalid_status = self.client.get("/api/owner/reports/?status=unknown")

        self.assertEqual(invalid_date.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(invalid_status.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_owner_cannot_patch_profile_or_read_owner_reports(self):
        self.client.force_authenticate(self.client_user)

        reports = self.client.get("/api/owner/reports/")
        self.assertEqual(reports.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(self.agent)
        response = self.client.patch("/api/me/", {"role": User.Role.OWNER})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.agent.refresh_from_db()
        self.assertEqual(self.agent.role, User.Role.AGENT)

    def test_authenticated_user_can_change_password_via_api(self):
        self.client.force_authenticate(self.client_user)

        response = self.client.post(
            "/api/auth/password/",
            {
                "old_password": "test-pass-123",
                "new_password1": "Fresh-pass-9942!",
                "new_password2": "Fresh-pass-9942!",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.client_user.refresh_from_db()
        self.assertTrue(self.client_user.check_password("Fresh-pass-9942!"))

    def test_password_change_rejects_a_wrong_current_password(self):
        self.client.force_authenticate(self.client_user)

        response = self.client.post(
            "/api/auth/password/",
            {
                "old_password": "wrong-password",
                "new_password1": "Fresh-pass-9942!",
                "new_password2": "Fresh-pass-9942!",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.client_user.refresh_from_db()
        self.assertTrue(self.client_user.check_password("test-pass-123"))

    def test_booking_contacts_are_included_for_authorized_booking_parties(self):
        self.agent.phone = "+237 600 000 002"
        self.agent.save(update_fields=["phone"])
        self.client_user.phone = "+237 600 000 003"
        self.client_user.save(update_fields=["phone"])
        booking = Booking.objects.create(
            client=self.client_user,
            agent=self.agent,
            service=self.service,
            scheduled_for=timezone.now() + timedelta(days=2),
        )
        self.client.force_authenticate(self.client_user)

        response = self.client.get(f"/api/bookings/{booking.reference}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["agent_phone"], self.agent.phone)
        self.assertIn("wa.me/", response.data["agent_whatsapp_href"])
        self.assertEqual(response.data["client_phone"], self.client_user.phone)

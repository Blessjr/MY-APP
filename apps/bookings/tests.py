"""Behaviour tests for roles, schedules, bookings and reporting.

These run against a throwaway test database, so the development data is never
touched.  Run with:  .\\manage.py test
"""

from datetime import datetime, time, timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import Activity, Availability, User
from apps.bookings.models import Booking
from apps.bookings.slots import available_slots
from apps.services.models import Service


def next_weekday(weekday: int):
    """A date at least 7 days ahead that falls on `weekday` (Mon=0)."""
    today = timezone.localdate()
    delta = (weekday - today.weekday()) % 7
    return today + timedelta(days=delta or 7)


class BookingTestBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.service = Service.objects.create(
            title="Web & Mobile Apps", slug="web-mobile-apps", is_active=True
        )
        cls.other_service = Service.objects.create(
            title="Logo Creation", slug="logo-creation", is_active=True
        )

        cls.owner = User.objects.create_user(
            username="owner", password="pass-12345", role=User.Role.OWNER
        )
        cls.agent = User.objects.create_user(
            username="agent", password="pass-12345", role=User.Role.AGENT
        )
        cls.agent.services.add(cls.service)
        cls.client_user = User.objects.create_user(
            username="client", password="pass-12345", role=User.Role.CLIENT
        )

        cls.monday = next_weekday(0)
        Availability.objects.create(
            agent=cls.agent, weekday=0, start_time=time(9), end_time=time(12)
        )

    def make_booking(self, client=None, agent=None, service=None, status=None):
        day = self.monday
        return Booking.objects.create(
            client=client or self.client_user,
            agent=agent or self.agent,
            service=service or self.service,
            scheduled_for=timezone.make_aware(
                datetime.combine(day, time(9, 0))
            ),
            status=status or Booking.Status.PENDING,
        )


class SlotTests(BookingTestBase):
    def test_slots_follow_availability_window(self):
        slots = available_slots(self.agent, self.service, self.monday)
        self.assertEqual(len(slots), 5)  # 09:00, 09:30, 10:00, 10:30, 11:00
        self.assertEqual(timezone.localtime(slots[0]).strftime("%H:%M"), "09:00")

    def test_existing_booking_removes_overlapping_slots(self):
        self.make_booking()
        slots = available_slots(self.agent, self.service, self.monday)
        times = [timezone.localtime(s).strftime("%H:%M") for s in slots]
        self.assertNotIn("09:00", times)
        self.assertNotIn("09:30", times)
        self.assertIn("10:00", times)

    def test_no_slots_without_availability(self):
        self.assertEqual(available_slots(self.agent, self.service, next_weekday(1)), [])


class RoleTests(BookingTestBase):
    def test_owner_can_act_as_agent_but_agent_cannot_be_owner(self):
        self.assertTrue(self.owner.can_act_as_agent)
        self.assertFalse(self.owner.is_agent)
        self.assertTrue(self.agent.can_act_as_agent)
        self.assertFalse(self.agent.is_owner)

    def test_superuser_is_forced_to_owner_role(self):
        root = User.objects.create_superuser(
            username="root", password="pass-12345", email="root@example.com"
        )
        self.assertEqual(root.role, User.Role.OWNER)

    def test_signup_always_creates_a_client(self):
        response = self.client.post(
            reverse("accounts:signup"),
            {
                "username": "newbie",
                "first_name": "New",
                "last_name": "Client",
                "email": "new@example.com",
                "phone": "+237600000000",
                "password1": "Str0ng-pass-99",
                "password2": "Str0ng-pass-99",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="newbie")
        self.assertEqual(user.role, User.Role.CLIENT)

    def test_client_cannot_open_owner_dashboard(self):
        self.client.force_login(self.client_user)
        response = self.client.get(reverse("accounts:owner_dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_agent_cannot_open_owner_dashboard(self):
        self.client.force_login(self.agent)
        response = self.client.get(reverse("accounts:owner_dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_owner_can_open_every_dashboard(self):
        self.client.force_login(self.owner)
        for name in (
            "accounts:owner_dashboard",
            "accounts:agent_dashboard",
            "accounts:owner_agents",
            "accounts:owner_reports",
        ):
            with self.subTest(view=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)


class WebBookingTests(BookingTestBase):
    def setUp(self):
        self.client.force_login(self.client_user)

    def test_client_books_an_available_slot(self):
        slot = available_slots(self.agent, self.service, self.monday)[0]
        response = self.client.post(
            reverse("bookings:new"),
            {
                "service": self.service.pk,
                "agent": self.agent.pk,
                "scheduled_for": timezone.localtime(slot).isoformat(),
                "notes": "First project",
            },
        )
        self.assertEqual(response.status_code, 302)
        booking = Booking.objects.get()
        self.assertEqual(booking.client, self.client_user)
        self.assertEqual(booking.status, Booking.Status.PENDING)
        self.assertTrue(booking.reference.startswith("NVQ-"))
        self.assertTrue(Activity.objects.filter(booking=booking).exists())

    def test_client_cannot_book_a_slot_outside_availability(self):
        slot = timezone.make_aware(
            datetime.combine(self.monday, time(14, 0))
        )
        response = self.client.post(
            reverse("bookings:new"),
            {
                "service": self.service.pk,
                "agent": self.agent.pk,
                "scheduled_for": slot.isoformat(),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Booking.objects.count(), 0)
        self.assertContains(response, "no longer available")

    def test_agent_must_offer_the_selected_service(self):
        response = self.client.post(
            reverse("bookings:new"),
            {
                "service": self.other_service.pk,
                "agent": self.agent.pk,
                "scheduled_for": timezone.now().isoformat(),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "does not offer this service")

    def test_client_can_cancel_own_booking(self):
        booking = self.make_booking()
        response = self.client.post(reverse("bookings:cancel", args=[booking.reference]))
        self.assertEqual(response.status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.CANCELLED)

    def test_agent_can_confirm_assigned_booking(self):
        booking = self.make_booking()
        self.client.force_login(self.agent)
        response = self.client.post(
            reverse("bookings:set_status", args=[booking.reference]),
            {"status": "confirmed"},
        )
        self.assertEqual(response.status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.CONFIRMED)

    def test_agent_cannot_manage_another_agents_booking(self):
        booking = self.make_booking()
        stranger = User.objects.create_user(
            username="stranger", password="pass-12345", role=User.Role.AGENT
        )
        self.client.force_login(stranger)
        response = self.client.post(
            reverse("bookings:set_status", args=[booking.reference]),
            {"status": "completed"},
        )
        self.assertEqual(response.status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.PENDING)

    def test_agent_cannot_skip_booking_status_transition(self):
        booking = self.make_booking()
        self.client.force_login(self.agent)

        response = self.client.post(
            reverse("bookings:set_status", args=[booking.reference]),
            {"status": Booking.Status.COMPLETED},
        )

        self.assertEqual(response.status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.PENDING)


class APITests(BookingTestBase):
    def setUp(self):
        self.api = APIClient()

    def test_register_creates_client_and_returns_profile(self):
        response = self.api.post(
            "/api/auth/register/",
            {
                "username": "apiclient",
                "first_name": "Api",
                "last_name": "Client",
                "email": "api@example.com",
                "phone": "+237600000001",
                "password": "Str0ng-pass-99",
                "password2": "Str0ng-pass-99",
            },
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["role"], "client")
        self.assertEqual(User.objects.get(username="apiclient").role, User.Role.CLIENT)

    def test_jwt_login_and_me(self):
        token = self.api.post(
            "/api/auth/token/", {"username": "client", "password": "pass-12345"}
        )
        self.assertEqual(token.status_code, 200)
        self.api.credentials(HTTP_AUTHORIZATION=f"Bearer {token.data['access']}")
        me = self.api.get("/api/me/")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data["username"], "client")

    def test_services_and_agents_are_public(self):
        self.assertEqual(self.api.get("/api/services/").status_code, 200)
        agents = self.api.get("/api/agents/")
        self.assertEqual(agents.status_code, 200)
        self.assertEqual(agents.data["count"], 2)  # agent + owner

    def test_agents_filtered_by_service(self):
        response = self.api.get(f"/api/agents/?service={self.other_service.pk}")
        self.assertEqual(response.data["count"], 0)

    def test_slots_action_returns_iso_datetimes(self):
        response = self.api.get(
            f"/api/agents/{self.agent.pk}/slots/?service={self.service.pk}"
            f"&date={self.monday.isoformat()}"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["slots"]), 5)

    def test_client_books_through_api(self):
        self.api.force_authenticate(self.client_user)
        slot = available_slots(self.agent, self.service, self.monday)[0]
        response = self.api.post(
            "/api/bookings/",
            {
                "service": self.service.pk,
                "agent": self.agent.pk,
                "scheduled_for": timezone.localtime(slot).isoformat(),
                "notes": "Via API",
            },
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["client_name"], "client")

    def test_duplicate_slot_is_rejected(self):
        self.api.force_authenticate(self.client_user)
        slot = available_slots(self.agent, self.service, self.monday)[0]
        payload = {
            "service": self.service.pk,
            "agent": self.agent.pk,
            "scheduled_for": timezone.localtime(slot).isoformat(),
        }
        self.assertEqual(self.api.post("/api/bookings/", payload).status_code, 201)
        self.assertEqual(self.api.post("/api/bookings/", payload).status_code, 400)

    def test_agent_cannot_create_bookings(self):
        self.api.force_authenticate(self.agent)
        response = self.api.post("/api/bookings/", {})
        self.assertEqual(response.status_code, 403)

    def test_agent_cannot_skip_booking_status_transition(self):
        booking = self.make_booking()
        self.api.force_authenticate(self.agent)

        response = self.api.post(
            f"/api/bookings/{booking.reference}/status/",
            {"status": Booking.Status.COMPLETED},
        )

        self.assertEqual(response.status_code, 400)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.PENDING)

    def test_completed_booking_cannot_be_reopened(self):
        booking = self.make_booking(status=Booking.Status.COMPLETED)
        self.api.force_authenticate(self.agent)

        response = self.api.post(
            f"/api/bookings/{booking.reference}/status/",
            {"status": Booking.Status.CONFIRMED},
        )

        self.assertEqual(response.status_code, 400)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.COMPLETED)

    def test_client_only_sees_own_bookings(self):
        self.make_booking()
        other = User.objects.create_user(
            username="otherclient", password="pass-12345", role=User.Role.CLIENT
        )
        self.make_booking(client=other)

        self.api.force_authenticate(self.client_user)
        response = self.api.get("/api/bookings/")
        self.assertEqual(response.data["count"], 1)

    def test_owner_report_lists_every_agent(self):
        self.make_booking(status=Booking.Status.COMPLETED)
        self.api.force_authenticate(self.owner)
        response = self.api.get("/api/owner/reports/")
        self.assertEqual(response.status_code, 200)
        agents = {row["agent_id"]: row for row in response.data["agents"]}
        self.assertEqual(agents[self.agent.pk]["completed"], 1)

    def test_client_cannot_read_owner_reports(self):
        self.api.force_authenticate(self.client_user)
        self.assertEqual(self.api.get("/api/owner/reports/").status_code, 403)

    def test_agent_schedule_endpoint_is_scoped_to_self(self):
        self.api.force_authenticate(self.agent)
        own = self.api.get("/api/agent/schedule/")
        self.assertEqual(own.status_code, 200)
        self.assertEqual(len(own.data), 1)
        created = self.api.post(
            "/api/agent/schedule/",
            {"weekday": 2, "start_time": "10:00", "end_time": "13:00"},
        )
        self.assertEqual(created.status_code, 201, created.data)
        self.assertEqual(Availability.objects.get(pk=created.data["id"]).agent, self.agent)

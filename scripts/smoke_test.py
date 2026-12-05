"""End-to-end smoke test through Django's test client.

Covers public pages, the contact form, client/agent/owner dashboards, booking
status changes and the JSON API. Everything it creates is deleted afterwards,
so it is safe to run against the development database.

Run:  .\\.venv\\Scripts\\python.exe scripts\\smoke_test.py
"""

import os
import sys
from datetime import datetime, time, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402
from django.urls import reverse  # noqa: E402
from django.utils import timezone  # noqa: E402

from apps.accounts.models import Availability, User  # noqa: E402
from apps.bookings.models import Booking  # noqa: E402
from apps.bookings.slots import available_slots  # noqa: E402
from apps.enquiries.models import Enquiry  # noqa: E402
from apps.services.models import Service  # noqa: E402

CLIENT_NAME = "smoke-client"
AGENT_NAME = "smoke-agent"
PASSWORD = "Smoke-pass-123"

failures = 0


def check(label, response, expected=200):
    global failures
    if isinstance(expected, (tuple, list)):
        ok = response.status_code in expected
    else:
        ok = response.status_code == expected
    failures += 0 if ok else 1
    size = len(response.content) if hasattr(response, "content") else 0
    print(f"{'OK  ' if ok else 'FAIL'} {response.status_code}  {size:>7} bytes  {label}")


def next_weekday(weekday: int):
    today = timezone.localdate()
    delta = (weekday - today.weekday()) % 7
    return today + timedelta(days=delta or 7)


def cleanup():
    User.objects.filter(username__in=[CLIENT_NAME, AGENT_NAME]).delete()
    Enquiry.objects.filter(email="smoke@example.com").delete()


# --------------------------------------------------------------- setup ----
cleanup()
service = Service.objects.filter(is_active=True).first()
if not service:
    sys.exit("No active services found. Run: manage.py seed_content")

client = Client()

# ------------------------------------------------------------ public -----
print("\n-- Public pages --")
public_urls = [
    ("/", "/"),
    ("/about/", "/about/"),
    ("/services/", "/services/"),
    ("/contact/", "/contact/"),
    ("/sitemap.xml", "/sitemap.xml"),
    ("/robots.txt", "/robots.txt"),
    ("/admin/login/", "/admin/login/"),
    ("/accounts/login/", "/accounts/login/"),
    ("/accounts/signup/", "/accounts/signup/"),
]
if service:
    public_urls.append((service.get_absolute_url(), "service detail"))
for url, label in public_urls:
    check(label, client.get(url))

print("\n-- Contact form --")
post = client.post(
    "/contact/",
    {
        "name": "Smoke Test",
        "email": "smoke@example.com",
        "phone": "+237 600 000 000",
        "service": "Web & Mobile Apps",
        "message": "This is an automated smoke test.",
    },
)
check("POST /contact/", post, (301, 302))

# ------------------------------------------------------------ client -----
print("\n-- Client flow --")
client_user = User.objects.create_user(
    username=CLIENT_NAME, email="smoke-client@example.com", password=PASSWORD, role=User.Role.CLIENT
)
login = client.post("/accounts/login/", {"username": CLIENT_NAME, "password": PASSWORD})
check("POST /accounts/login/", login, (301, 302))
check("client dashboard", client.get("/accounts/dashboard/"), (301, 302))
check("client overview", client.get("/accounts/dashboard/client/"))
check("booking form", client.get("/bookings/new/"))
check("my bookings", client.get("/bookings/mine/"))
check("API /api/me/", client.get("/api/me/"))
check("API services", client.get("/api/services/"))
check("API agents", client.get("/api/agents/"))
check("client cannot open owner area", client.get("/accounts/dashboard/owner/"), 403)

# A real booking: client books, agent confirms.
agent_user = User.objects.create_user(
    username=AGENT_NAME, email="smoke-agent@example.com", password=PASSWORD, role=User.Role.AGENT
)
agent_user.services.add(service)
monday = next_weekday(0)
Availability.objects.create(
    agent=agent_user, weekday=0, start_time=time(9), end_time=time(12)
)
slots = available_slots(agent_user, service, monday)
if slots:
    check(
        "POST booking",
        client.post(
            reverse("bookings:new"),
            {
                "service": service.pk,
                "agent": agent_user.pk,
                "scheduled_for": timezone.localtime(slots[0]).isoformat(),
                "notes": "Smoke test booking",
            },
        ),
        (301, 302),
    )
    booking = Booking.objects.filter(client=client_user).first()
    print(f"{'OK  ' if booking else 'FAIL'} booking created".ljust(30), booking.reference if booking else "-")
    failures += 0 if booking else 1
else:
    print("SKIP  no slots available for the smoke agent")
    booking = None

# ------------------------------------------------------------- agent -----
print("\n-- Agent flow --")
client.force_login(agent_user)
check("agent overview", client.get("/accounts/dashboard/agent/"))
check("agent bookings", client.get("/bookings/staff/"))
check("agent schedule", client.get("/accounts/dashboard/agent/schedule/"))
check("agent activities", client.get("/accounts/dashboard/agent/activities/"))
check("agent cannot open owner area", client.get("/accounts/dashboard/owner/"), 403)
check("API agent schedule", client.get("/api/agent/schedule/"))

if booking:
    check(
        "POST confirm booking",
        client.post(
            reverse("bookings:set_status", args=[booking.reference]),
            {"status": "confirmed"},
        ),
        (301, 302),
    )
    booking.refresh_from_db()
    print(f"{'OK  ' if booking.status == 'confirmed' else 'FAIL'} booking confirmed".ljust(30), booking.status)
    failures += 0 if booking.status == "confirmed" else 1

# ------------------------------------------------------------- owner -----
print("\n-- Owner flow --")
owner = User.objects.filter(role=User.Role.OWNER, is_active=True).first()
if owner:
    client.force_login(owner)
    check("owner overview", client.get("/accounts/dashboard/owner/"))
    check("owner agents", client.get("/accounts/dashboard/owner/agents/"))
    check("owner reports", client.get("/accounts/dashboard/owner/reports/"))
    check("owner report CSV", client.get("/accounts/dashboard/owner/reports/?export=csv"))
    check("API owner reports", client.get("/api/owner/reports/"))
    check("API owner agents", client.get("/api/owner/agents/"))
else:
    print("SKIP  no owner account found (run createsuperuser)")

# --------------------------------------------------------------- JWT -----
print("\n-- JWT --")
token = client.post(
    "/api/auth/token/",
    {"username": CLIENT_NAME, "password": PASSWORD},
    content_type="application/json",
)
check("POST /api/auth/token/", token)
if token.status_code == 200:
    api = Client(HTTP_AUTHORIZATION=f"Bearer {token.json()['access']}")
    check("API /api/bookings/ with JWT", api.get("/api/bookings/"))

cleanup()
print("\nFAILURES:", failures)
sys.exit(1 if failures else 0)

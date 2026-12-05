"""Create the demo agent/client pair and one live booking.

Safe to run more than once: accounts are matched by username, availability by
weekday/start time, and the booking is only created when Claire has no active
booking with Jason.

Usage:  .\\.venv\\Scripts\\python.exe scripts/seed_test_users.py
"""

import os
import sys
from datetime import time, timedelta
from pathlib import Path

import django

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
django.setup()

from django.utils import timezone  # noqa: E402

from apps.accounts.models import Availability, User  # noqa: E402
from apps.bookings.models import Booking  # noqa: E402
from apps.bookings.slots import available_slots  # noqa: E402
from apps.services.models import Service  # noqa: E402


def main() -> None:
    service = Service.objects.filter(is_active=True).first()
    if service is None:
        raise SystemExit("Create at least one active service before seeding users.")

    agent, _ = User.objects.get_or_create(username="Jason")
    agent.role = User.Role.AGENT
    agent.first_name = "Jason"
    agent.last_name = "Mbeki"
    agent.email = "jason@noventiq.test"
    agent.phone = "+237 670 20 78 74"
    agent.is_active = True
    agent.bio = "Client-focused technology consultant helping teams launch and support digital products."
    agent.set_password("Jason123")
    agent.save()
    agent.services.set(Service.objects.filter(is_active=True)[:3])

    for weekday in range(0, 5):  # Monday to Friday
        Availability.objects.get_or_create(
            agent=agent,
            weekday=weekday,
            start_time=time(9, 0),
            defaults={"end_time": time(17, 0), "is_active": True},
        )

    client, _ = User.objects.get_or_create(username="Claire")
    client.role = User.Role.CLIENT
    client.first_name = "Claire"
    client.last_name = "Nganou"
    client.email = "claire@noventiq.test"
    client.phone = "+237 670 20 78 75"
    client.is_active = True
    client.set_password("claire123")
    client.save()

    booking = (
        Booking.objects.filter(client=client, agent=agent)
        .exclude(status=Booking.Status.CANCELLED)
        .first()
    )
    if booking is None:
        slot = None
        today = timezone.localdate()
        for offset in range(1, 15):
            day = today + timedelta(days=offset)
            slots = available_slots(agent, service, day)
            if slots:
                slot = slots[0]
                break
        if slot is None:
            raise SystemExit("No available slot found for Jason in the next two weeks.")

        booking = Booking.objects.create(
            client=client,
            service=service,
            agent=agent,
            scheduled_for=slot,
            duration_minutes=service.duration_minutes or 60,
            price=service.price_from,
            status=Booking.Status.CONFIRMED,
            notes="Demo booking: Claire with Jason.",
        )

    local_when = timezone.localtime(booking.scheduled_for).strftime("%a %d %b %Y, %H:%M")
    print("Test accounts ready")
    print(f"  Agent   Jason  / Jason123   (pk={agent.pk})")
    print(f"  Client  Claire / claire123  (pk={client.pk})")
    print(f"  Booking {booking.reference} · {booking.service_name} · {local_when} · {booking.get_status_display()}")


if __name__ == "__main__":
    main()

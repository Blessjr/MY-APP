from datetime import datetime, time, timedelta

from django.utils import timezone

from apps.accounts.models import Availability, TimeOff
from apps.bookings.models import Booking

SLOT_STEP_MINUTES = 30


def _aware(day, at: time) -> datetime:
    """Combine a date and time into a timezone-aware datetime."""
    naive = datetime.combine(day, at)
    if timezone.is_naive(naive):
        return timezone.make_aware(naive, timezone.get_current_timezone())
    return naive


def _busy_ranges(agent, day):
    bookings = Booking.objects.filter(
        agent=agent,
        scheduled_for__date=day,
        status__in=Booking.ACTIVE_STATUSES,
    ).only("scheduled_for", "duration_minutes")
    return [(b.scheduled_for, b.ends_at) for b in bookings]


def _overlaps(start, end, busy) -> bool:
    return any(start < busy_end and end > busy_start for busy_start, busy_end in busy)


def agent_is_off(agent, day) -> bool:
    return TimeOff.objects.filter(
        agent=agent, start_date__lte=day, end_date__gte=day
    ).exists()


def available_slots(agent, service=None, day=None, limit=None):
    """Return bookable start times for an agent on a given date.

    Slots step every 30 minutes inside each active availability window, skip
    times already blocked by an active booking, skip the agent's time off, and
    never return a time in the past.
    """
    day = day or timezone.localdate()
    duration = timedelta(minutes=getattr(service, "duration_minutes", 60) or 60)

    if agent_is_off(agent, day):
        return []

    windows = Availability.objects.filter(
        agent=agent, weekday=day.weekday(), is_active=True
    )
    if not windows:
        return []

    busy = _busy_ranges(agent, day)
    now = timezone.now()
    slots = []

    for window in windows:
        cursor = _aware(day, window.start_time)
        window_end = _aware(day, window.end_time)

        # Step back to a clean boundary relative to the window start.
        while cursor + duration <= window_end:
            if cursor >= now and not _overlaps(cursor, cursor + duration, busy):
                slots.append(cursor)
            cursor += timedelta(minutes=SLOT_STEP_MINUTES)

    unique = sorted(set(slots))
    return unique[:limit] if limit else unique

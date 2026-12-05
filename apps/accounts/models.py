import uuid

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q


class User(AbstractUser):
    """Company account with one of three roles.

    Role hierarchy is deliberately simple:
      - OWNER  : owns the business, manages agents, sees every report
      - AGENT  : delivers services, manages own schedule and activities
      - CLIENT : self-registers, books services, sees only their own bookings

    An owner *may* act as an agent (can_act_as_agent). An agent never gains
    owner powers. Clients never reach staff dashboards.
    """

    class Role(models.TextChoices):
        OWNER = "owner", "Owner"
        AGENT = "agent", "Agent"
        CLIENT = "client", "Client"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.CLIENT)
    phone = models.CharField(max_length=40, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    bio = models.TextField(blank=True, help_text="Short public bio for agents.")
    services = models.ManyToManyField(
        "services.Service",
        blank=True,
        related_name="agents",
        help_text="Services this agent can deliver.",
    )

    # --- Capability helpers (never set these directly) --------------------
    @property
    def is_owner(self) -> bool:
        return self.role == self.Role.OWNER

    @property
    def is_agent(self) -> bool:
        return self.role == self.Role.AGENT

    @property
    def is_client(self) -> bool:
        return self.role == self.Role.CLIENT

    @property
    def can_act_as_agent(self) -> bool:
        """Owners can cover agent work; agents cannot act as owners."""
        return self.role in {self.Role.OWNER, self.Role.AGENT}

    @property
    def is_staff_member(self) -> bool:
        return self.can_act_as_agent

    @property
    def display_name(self) -> str:
        return self.get_full_name() or self.username

    @property
    def initials(self) -> str:
        parts = [p for p in (self.first_name, self.last_name) if p]
        if parts:
            return "".join(part[0] for part in parts[:2]).upper()
        return (self.username[:2] or "?").upper()

    @property
    def whatsapp_number(self) -> str:
        return "".join(c for c in self.phone if c.isdigit())

    @property
    def whatsapp_href(self) -> str:
        """Open a WhatsApp chat with this user (numbers must include country code)."""
        if not self.whatsapp_number:
            return ""
        from urllib.parse import quote

        message = quote(
            f"Hello {self.display_name}, I would like to follow up on our booking."
        )
        return f"https://wa.me/{self.whatsapp_number}?text={message}"

    def save(self, *args, **kwargs):
        # A superuser must never be locked out of the owner dashboard.
        if self.is_superuser:
            self.role = self.Role.OWNER
        super().save(*args, **kwargs)


class Weekday(models.IntegerChoices):
    MONDAY = 0, "Monday"
    TUESDAY = 1, "Tuesday"
    WEDNESDAY = 2, "Wednesday"
    THURSDAY = 3, "Thursday"
    FRIDAY = 4, "Friday"
    SATURDAY = 5, "Saturday"
    SUNDAY = 6, "Sunday"


class Availability(models.Model):
    """A recurring weekly working window for an agent."""

    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="availability",
        limit_choices_to={"role__in": [User.Role.OWNER, User.Role.AGENT]},
    )
    weekday = models.PositiveSmallIntegerField(choices=Weekday.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["weekday", "start_time"]
        verbose_name = "Availability window"
        verbose_name_plural = "Availability windows"
        constraints = [
            models.UniqueConstraint(
                fields=["agent", "weekday", "start_time"], name="uniq_agent_weekday_start"
            ),
            models.CheckConstraint(
                condition=Q(end_time__gt=F("start_time")), name="availability_end_after_start"
            ),
        ]

    def __str__(self) -> str:
        return f"{self.get_weekday_display()} {self.start_time:%H:%M}–{self.end_time:%H:%M}"

    def clean(self):
        if self.start_time and self.end_time and self.start_time >= self.end_time:
            raise ValidationError({"end_time": "End time must be after start time."})


class TimeOff(models.Model):
    """A date range when an agent is unavailable (leave, sickness, holiday)."""

    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="time_off",
        limit_choices_to={"role__in": [User.Role.OWNER, User.Role.AGENT]},
    )
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.CharField(max_length=160, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["start_date"]
        verbose_name = "Time off"
        verbose_name_plural = "Time off"

    def __str__(self) -> str:
        return f"{self.agent.display_name}: {self.start_date} – {self.end_date}"

    def clean(self):
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValidationError({"end_date": "End date must be on or after the start date."})


class Activity(models.Model):
    """Audit trail of staff actions, shown on agent and owner dashboards."""

    class Kind(models.TextChoices):
        BOOKING_CREATED = "booking_created", "Booking created"
        STATUS_CHANGED = "status_changed", "Booking status changed"
        SCHEDULE_UPDATED = "schedule_updated", "Schedule updated"
        TIME_OFF_ADDED = "time_off_added", "Time off added"
        NOTE = "note", "Note"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="activities"
    )
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.NOTE)
    message = models.CharField(max_length=255)
    booking = models.ForeignKey(
        "bookings.Booking",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activities",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Activity"
        verbose_name_plural = "Activities"

    def __str__(self) -> str:
        return f"{self.user.display_name}: {self.message}"


def generate_reference() -> str:
    return f"NVQ-{uuid.uuid4().hex[:8].upper()}"

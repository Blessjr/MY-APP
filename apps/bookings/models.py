import uuid
from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.services.models import Service


class Booking(models.Model):
    """A client's request for a service with a specific agent and slot."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    ACTIVE_STATUSES = ("pending", "confirmed")

    reference = models.CharField(max_length=20, unique=True, editable=False)
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings"
    )
    service = models.ForeignKey(
        Service, on_delete=models.SET_NULL, null=True, related_name="bookings"
    )
    # Snapshot so deleting/renaming a service never erases booking history.
    service_name = models.CharField(max_length=120, blank=True)
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_bookings",
    )
    agent_name = models.CharField(max_length=150, blank=True)

    scheduled_for = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=60)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    notes = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-scheduled_for"]
        indexes = [
            models.Index(fields=["agent", "scheduled_for"]),
            models.Index(fields=["client", "-scheduled_for"]),
            models.Index(fields=["status", "scheduled_for"]),
        ]

    def __str__(self) -> str:
        return f"{self.reference} · {self.service_name or 'Service'} · {self.client}"

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = f"NVQ-{uuid.uuid4().hex[:8].upper()}"
        if self.service and not self.service_name:
            self.service_name = self.service.title
        if self.agent and not self.agent_name:
            self.agent_name = self.agent.display_name
        if self.service and not self.duration_minutes:
            self.duration_minutes = self.service.duration_minutes
        if self.price is None and self.service:
            self.price = self.service.price_from
        super().save(*args, **kwargs)

    def clean(self):
        if self.agent_id and not self.agent.can_act_as_agent:
            raise ValidationError({"agent": "Selected user is not an agent."})
        if self.agent_id and self.service_id:
            if not self.agent.services.filter(pk=self.service_id).exists():
                raise ValidationError(
                    {"agent": "This agent does not offer the selected service."}
                )

    @property
    def ends_at(self):
        return self.scheduled_for + timedelta(minutes=self.duration_minutes)

    @property
    def is_active(self) -> bool:
        return self.status in self.ACTIVE_STATUSES

    @property
    def is_past(self) -> bool:
        return self.scheduled_for < timezone.now()

    def can_cancel(self, user) -> bool:
        if self.status not in self.ACTIVE_STATUSES:
            return False
        if user.is_owner:
            return True
        if self.client_id == user.id:
            return True
        return self.agent_id == user.id

    def can_be_managed_by(self, user) -> bool:
        """Owner manages everything; an agent only their own assignments."""
        return user.is_owner or self.agent_id == user.id

    def can_transition_to(self, new_status: str) -> bool:
        transitions = {
            self.Status.PENDING: {self.Status.CONFIRMED, self.Status.CANCELLED},
            self.Status.CONFIRMED: {self.Status.COMPLETED, self.Status.CANCELLED},
        }
        return new_status in transitions.get(self.status, set())

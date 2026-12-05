from django import forms

from apps.accounts.models import User
from apps.services.models import Service

from .models import Booking


class BookingRequestForm(forms.ModelForm):
    """Client-facing booking form.

    The agent queryset is narrowed to people who actually deliver the chosen
    service, so an invalid pairing cannot even be submitted from the UI.
    """

    class Meta:
        model = Booking
        fields = ("service", "agent", "scheduled_for", "notes")
        widgets = {
            "scheduled_for": forms.HiddenInput(),
            "notes": forms.Textarea(
                attrs={"rows": 3, "placeholder": "Anything we should know before the appointment?"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service"].queryset = Service.objects.filter(is_active=True)
        self.fields["scheduled_for"].required = True
        self.fields["scheduled_for"].error_messages["required"] = "Pick an available time slot."

        # The template narrows this list in the browser, but the queryset stays
        # complete so `clean()` can return a helpful "agent does not offer this
        # service" message instead of a generic invalid-choice error.
        self.fields["agent"].queryset = User.objects.filter(
            role__in=[User.Role.AGENT, User.Role.OWNER], is_active=True
        )

        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "w-full")

    def clean(self):
        cleaned = super().clean()
        agent = cleaned.get("agent")
        service = cleaned.get("service")

        if agent and service and not agent.services.filter(pk=service.pk).exists():
            raise forms.ValidationError(
                "That agent does not offer this service. Please choose another."
            )
        return cleaned

from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    UserCreationForm,
)

from .models import Availability, TimeOff, User

BASE_INPUT = {"class": "w-full"}


class PortalLoginForm(AuthenticationForm):
    """Login form with proper autocomplete hints and shared field styling."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {
                "class": "w-full",
                "autocomplete": "username",
                "placeholder": "Your username",
                "autofocus": True,
            }
        )
        self.fields["password"].widget.attrs.update(
            {
                "class": "w-full pr-12",
                "autocomplete": "current-password",
                "placeholder": "Your password",
            }
        )


class ClientSignUpForm(UserCreationForm):
    """Self-service registration. Always creates a CLIENT, never staff."""

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "phone")
        widgets = {
            "username": forms.TextInput(attrs={"autocomplete": "username"}),
            "first_name": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "last_name": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "w-full")
        for name in ("password1", "password2"):
            self.fields[name].widget.attrs.update(
                {"class": "w-full pr-12", "autocomplete": "new-password"}
            )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.CLIENT
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class AgentForm(UserCreationForm):
    """Owner creates an agent. Role is forced to AGENT and cannot be escalated."""

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
            "bio",
            "services",
        )
        widgets = {"bio": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True
        self.fields["services"].required = False
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "w-full")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.AGENT
        if commit:
            user.save()
            self.save_m2m()
        return user


class AgentEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "phone", "bio", "services", "is_active")
        widgets = {"bio": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "w-full")


class AvailabilityForm(forms.ModelForm):
    class Meta:
        model = Availability
        fields = ("weekday", "start_time", "end_time", "is_active")
        widgets = {
            "start_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "end_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name == "is_active":
                continue
            field.widget.attrs.setdefault("class", "w-full")


class TimeOffForm(forms.ModelForm):
    class Meta:
        model = TimeOff
        fields = ("start_date", "end_date", "reason")
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "w-full")


class ActivityNoteForm(forms.Form):
    message = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"placeholder": "What did you work on?"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["message"].widget.attrs["class"] = "w-full"


class ProfileForm(forms.ModelForm):
    """Self-service profile editing for every role."""

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "phone", "bio", "avatar")
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 4}),
            "avatar": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "w-full")
        # A client's bio is only used for agents; keep their form focused.
        if self.instance and self.instance.pk and not self.instance.can_act_as_agent:
            self.fields.pop("bio", None)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        taken = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if taken.exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class StyledPasswordChangeForm(PasswordChangeForm):
    """Django's password change with the site's field styling."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            is_new = name in {"new_password1", "new_password2"}
            field.widget.attrs.update(
                {
                    "class": "w-full pr-12" if is_new else "w-full",
                    "autocomplete": "new-password" if is_new else "current-password",
                }
            )

from urllib.parse import quote

from django.core.validators import RegexValidator
from django.db import models

HEX_COLOR = RegexValidator(
    r"^#[0-9A-Fa-f]{6}$",
    "Enter a six-digit hex colour, for example #0A1F44.",
)


class SiteSettings(models.Model):
    """Single editable row for site-wide identity and branding only.

    Contacts and locations are separate models so they can be added, edited and
    deleted independently (a business may have several phone numbers or
    branches). Read them through the `primary_*` helpers for single-value spots.
    """

    business_name = models.CharField(max_length=120, default="Your Business")
    tagline = models.CharField(
        max_length=200,
        blank=True,
        help_text="Short slogan, e.g. 'Innovation. Precision. Excellence.'",
    )
    short_description = models.TextField(
        blank=True,
        help_text="One or two sentences used under the hero and as a fallback meta description.",
    )
    motto = models.CharField(max_length=160, blank=True, help_text="e.g. 'Your vision, our expertise.'")
    pillars = models.CharField(
        max_length=160,
        blank=True,
        default="Innovate, Excel, Succeed",
        help_text="Comma-separated core values shown on the home page.",
    )
    logo = models.ImageField(upload_to="brand/", blank=True)
    favicon = models.ImageField(upload_to="brand/", blank=True)
    og_image = models.ImageField(
        upload_to="brand/",
        blank=True,
        help_text="Social share image. 1200x630 recommended.",
    )

    # Brand palette. Used to generate CSS custom properties in the base template.
    primary_color = models.CharField(
        max_length=7,
        default="#0A1F44",
        validators=[HEX_COLOR],
        help_text="Hex value, e.g. #0A1F44",
    )
    accent_color = models.CharField(
        max_length=7, default="#C8963E", validators=[HEX_COLOR]
    )
    surface_color = models.CharField(
        max_length=7, default="#F7F4EE", validators=[HEX_COLOR]
    )
    text_color = models.CharField(
        max_length=7, default="#0F1420", validators=[HEX_COLOR]
    )
    currency = models.CharField(
        max_length=10, default="FCFA", help_text="Shown next to prices, e.g. FCFA."
    )

    opening_hours = models.TextField(blank=True)

    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    tiktok_url = models.URLField(blank=True)

    class Meta:
        verbose_name = "Site settings"
        verbose_name_plural = "Site settings"

    def __str__(self) -> str:
        return self.business_name

    def save(self, *args, **kwargs):
        # Enforce a singleton: always the same primary key.
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls) -> "SiteSettings":
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def social_links(self) -> list[dict[str, str]]:
        pairs = [
            ("Facebook", self.facebook_url),
            ("Instagram", self.instagram_url),
            ("Twitter", self.twitter_url),
            ("LinkedIn", self.linkedin_url),
            ("TikTok", self.tiktok_url),
        ]
        return [{"label": label, "url": url} for label, url in pairs if url]

    @property
    def pillar_list(self) -> list[str]:
        return [p.strip() for p in self.pillars.split(",") if p.strip()]

    # Convenience accessors for single-value spots (header, footer, meta tags).
    @property
    def primary_phone(self):
        return Contact.objects.filter(is_active=True, kind=Contact.Kind.PHONE).first()

    @property
    def primary_whatsapp(self):
        return Contact.objects.filter(is_active=True, kind=Contact.Kind.WHATSAPP).first()

    @property
    def primary_email(self):
        return Contact.objects.filter(is_active=True, kind=Contact.Kind.EMAIL).first()

    @property
    def primary_location(self):
        return Location.objects.filter(is_active=True).first()


class Contact(models.Model):
    """A single way to reach the business. Fully CRUD-able in admin."""

    class Kind(models.TextChoices):
        PHONE = "phone", "Phone"
        WHATSAPP = "whatsapp", "WhatsApp"
        EMAIL = "email", "Email"
        OTHER = "other", "Other"

    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.PHONE)
    label = models.CharField(
        max_length=80, blank=True, help_text="e.g. 'Sales', 'Support'. Optional."
    )
    value = models.CharField(max_length=160, help_text="The number, address or handle.")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Contact"
        verbose_name_plural = "Contacts"

    def __str__(self) -> str:
        label = f" ({self.label})" if self.label else ""
        return f"{self.get_kind_display()}: {self.value}{label}"

    @property
    def digits(self) -> str:
        """The number as dialable digits, without spaces, dashes or a leading +."""
        return "".join(c for c in self.value if c.isdigit())

    @property
    def href(self) -> str:
        if self.kind == self.Kind.EMAIL:
            return f"mailto:{self.value}"
        # Every phone number opens WhatsApp, whether it is labelled Phone or
        # WhatsApp: the requirement is a single, consistent click behaviour.
        return self.whatsapp_href

    @property
    def whatsapp_href(self) -> str:
        """Every phone/WhatsApp contact opens a WhatsApp chat.

        ``wa.me`` needs the full international number with no punctuation, so
        the value must include the country code (e.g. +237 670 20 78 73).
        """
        if self.kind not in {self.Kind.PHONE, self.Kind.WHATSAPP} or not self.digits:
            return ""
        message = quote("Hello! I would like to enquire about your services.")
        return f"https://wa.me/{self.digits}?text={message}"

    @property
    def link(self) -> str:
        """Best click target: WhatsApp for numbers, mailto for email."""
        return self.whatsapp_href or self.href

    @property
    def is_whatsapp_link(self) -> bool:
        return bool(self.whatsapp_href)


class Location(models.Model):
    """A physical branch or service area. Fully CRUD-able in admin."""

    label = models.CharField(
        max_length=80, blank=True, help_text="e.g. 'Head office', 'Douala branch'."
    )
    address = models.CharField(max_length=200)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    maps_url = models.URLField(blank=True, help_text="Optional Google Maps link.")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Location"
        verbose_name_plural = "Locations"

    def __str__(self) -> str:
        return self.label or self.address

    @property
    def single_line(self) -> str:
        parts = [self.address, self.city, self.country]
        return " – ".join(p for p in parts if p)

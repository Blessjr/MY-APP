from django.db import models


class Service(models.Model):
    """A service offered by the business, derived from the flyer's offer list."""

    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    summary = models.CharField(
        max_length=240, help_text="One-line description shown on the services grid."
    )
    description = models.TextField(blank=True, help_text="Full description for the detail page.")
    icon = models.CharField(
        max_length=60,
        blank=True,
        help_text="Optional icon keyword, e.g. 'wrench', 'shield', 'sparkles'.",
    )
    image = models.ImageField(upload_to="services/", blank=True)
    price_from = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    duration_minutes = models.PositiveIntegerField(
        default=60, help_text="Default appointment length in minutes."
    )
    is_featured = models.BooleanField(default=False, help_text="Show on the home page.")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title"]
        indexes = [models.Index(fields=["is_active", "order"])]

    def __str__(self) -> str:
        return self.title

    def get_absolute_url(self) -> str:
        from django.urls import reverse

        return reverse("services:detail", kwargs={"slug": self.slug})

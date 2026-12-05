from django.db import models


class Enquiry(models.Model):
    """A contact-form submission, stored before any email is attempted."""

    class Source(models.TextChoices):
        CONTACT = "contact", "Contact page"
        SERVICE = "service", "Service page"
        HOME = "home", "Home page"

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    service = models.CharField(max_length=120, blank=True)
    message = models.TextField()
    source = models.CharField(
        max_length=20, choices=Source.choices, default=Source.CONTACT
    )
    is_handled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Enquiry"
        verbose_name_plural = "Enquiries"

    def __str__(self) -> str:
        return f"{self.name} <{self.email}>"

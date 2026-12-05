from django.db import models


class Highlight(models.Model):
    """A short trust badge / value proposition shown on the home page.

    Flyer examples: 'Quality Guaranteed', 'Responsive Support'.
    """

    title = models.CharField(max_length=80)
    description = models.CharField(max_length=200, blank=True)
    icon = models.CharField(
        max_length=60, blank=True, help_text="Optional icon keyword, e.g. 'shield', 'bolt'."
    )
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Highlight"
        verbose_name_plural = "Highlights"

    def __str__(self) -> str:
        return self.title

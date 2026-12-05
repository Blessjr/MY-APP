import logging

from django.conf import settings
from django.core.mail import send_mail

from .models import Enquiry

logger = logging.getLogger(__name__)


def notify_enquiry(enquiry: Enquiry) -> None:
    recipient = settings.CONTACT_NOTIFICATION_EMAIL
    if not recipient:
        return

    body = (
        f"New enquiry from {enquiry.name}\n"
        f"Email: {enquiry.email}\n"
        f"Phone: {enquiry.phone or '—'}\n"
        f"Service: {enquiry.service or '—'}\n"
        f"Source: {enquiry.get_source_display()}\n\n"
        f"{enquiry.message}\n"
    )
    try:
        send_mail(
            subject=f"New enquiry: {enquiry.name}",
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            fail_silently=False,
        )
    except Exception:  # noqa: BLE001 - email must never break the request
        logger.exception("Failed to send enquiry notification for %s", enquiry.pk)

import logging

from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from .forms import EnquiryForm
from .models import Enquiry

logger = logging.getLogger(__name__)


def _notify(enquiry: Enquiry) -> None:
    """Email the business about a new enquiry. Never let email failure lose the lead."""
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


@require_http_methods(["GET", "POST"])
def contact(request):
    source = request.GET.get("source", Enquiry.Source.CONTACT)
    if source not in Enquiry.Source.values:
        source = Enquiry.Source.CONTACT

    if request.method == "POST":
        form = EnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save(commit=False)
            enquiry.source = source
            enquiry.save()
            _notify(enquiry)
            # The template shows its own confirmation banner off ?sent=1, so no
            # messages framework entry is added here (avoids two banners).
            return redirect(f"{reverse('enquiries:contact')}?sent=1")
    else:
        form = EnquiryForm()

    return render(
        request,
        "pages/contact.html",
        {"form": form, "sent": request.GET.get("sent") == "1"},
    )

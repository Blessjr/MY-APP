from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from .forms import EnquiryForm
from .models import Enquiry
from .notifications import notify_enquiry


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
            notify_enquiry(enquiry)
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

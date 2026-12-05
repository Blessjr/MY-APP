from datetime import datetime

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from apps.accounts.activity import log_activity
from apps.accounts.decorators import client_required, staff_required
from apps.accounts.models import Activity, User
from apps.services.models import Service

from .forms import BookingRequestForm
from .models import Booking
from .slots import available_slots


def _slots_payload(agent, service, day):
    slots = available_slots(agent, service, day)
    return [timezone.localtime(slot).isoformat() for slot in slots]


@require_GET
def slots_json(request):
    """JSON list of bookable ISO datetimes, used by both web and Flutter."""
    agent_id = request.GET.get("agent")
    service_id = request.GET.get("service")
    date_str = request.GET.get("date")

    if not agent_id or not date_str:
        return JsonResponse({"slots": [], "error": "agent and date are required"}, status=400)

    agent = get_object_or_404(User, pk=agent_id)
    if not agent.can_act_as_agent:
        return JsonResponse({"slots": [], "error": "not an agent"}, status=400)

    service = Service.objects.filter(pk=service_id).first() if service_id else None

    try:
        day = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return JsonResponse({"slots": [], "error": "date must be YYYY-MM-DD"}, status=400)

    return JsonResponse({"slots": _slots_payload(agent, service, day)})


@client_required
def booking_new(request):
    initial = {}
    if request.GET.get("service"):
        initial["service"] = Service.objects.filter(slug=request.GET["service"]).first()

    if request.method == "POST":
        form = BookingRequestForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.client = request.user

            # Never trust the posted datetime: it must be a real slot.
            valid = available_slots(booking.agent, booking.service, timezone.localdate(booking.scheduled_for))
            if booking.scheduled_for not in valid:
                form.add_error("scheduled_for", "That slot is no longer available. Please pick another.")
            else:
                booking.save()
                log_activity(
                    booking.agent,
                    Activity.Kind.BOOKING_CREATED,
                    f"New booking {booking.reference} from {request.user.display_name}",
                    booking,
                )
                messages.success(
                    request,
                    f"Booking {booking.reference} received. We'll confirm it shortly.",
                )
                return redirect("bookings:mine")
    else:
        form = BookingRequestForm(initial=initial)

    agents = (
        User.objects.filter(role__in=[User.Role.AGENT, User.Role.OWNER], is_active=True)
        .prefetch_related("services")
        .order_by("first_name", "username")
    )

    return render(
        request,
        "dashboard/booking_new.html",
        {
            "form": form,
            "agents": agents,
            "services": Service.objects.filter(is_active=True),
            "today": timezone.localdate(),
        },
    )


@client_required
def my_bookings(request):
    bookings = (
        Booking.objects.filter(client=request.user)
        .select_related("service", "agent")
        .order_by("-scheduled_for")
    )
    now = timezone.now()
    upcoming = [b for b in bookings if b.scheduled_for >= now and b.is_active]
    past = [b for b in bookings if b not in upcoming]
    return render(
        request, "dashboard/my_bookings.html", {"upcoming": upcoming, "past": past}
    )


@require_POST
def booking_cancel(request, reference):
    booking = get_object_or_404(Booking, reference=reference)
    user = request.user

    if not user.is_authenticated or not booking.can_cancel(user):
        messages.error(request, "This booking cannot be cancelled.")
        return redirect("accounts:dashboard")

    old = booking.get_status_display()
    booking.status = Booking.Status.CANCELLED
    booking.save(update_fields=["status", "updated_at"])

    if booking.agent_id:
        log_activity(
            booking.agent,
            Activity.Kind.STATUS_CHANGED,
            f"{booking.reference}: {old} → Cancelled by {user.display_name}",
            booking,
        )
    messages.success(request, f"Booking {booking.reference} cancelled.")
    return redirect("accounts:dashboard" if user.is_client else "bookings:agent_list")


@staff_required
def agent_bookings(request):
    agents_qs = Booking.objects.filter(agent__isnull=False)

    selected_agent = request.GET.get("agent") or ""
    if selected_agent and not selected_agent.isdigit():
        selected_agent = ""

    if request.user.is_owner and selected_agent:
        bookings = agents_qs.filter(agent_id=selected_agent)
    elif request.user.is_owner:
        bookings = agents_qs
    else:
        bookings = agents_qs.filter(agent=request.user)

    status = request.GET.get("status")
    if status in Booking.Status.values:
        bookings = bookings.filter(status=status)

    bookings = bookings.select_related("client", "service", "agent").order_by("-scheduled_for")

    return render(
        request,
        "dashboard/agent_bookings.html",
        {
            "bookings": bookings,
            "statuses": Booking.Status.choices,
            "agents": User.objects.filter(
                role__in=[User.Role.AGENT, User.Role.OWNER], is_active=True
            ),
            "selected_status": status or "",
            "selected_agent": selected_agent,
        },
    )


@require_POST
@staff_required
def booking_set_status(request, reference):
    booking = get_object_or_404(Booking, reference=reference)

    if not booking.can_be_managed_by(request.user):
        messages.error(request, "You cannot manage this booking.")
        return redirect("bookings:agent_list")

    new_status = request.POST.get("status")
    if new_status not in Booking.Status.values:
        messages.error(request, "Unknown status.")
        return redirect("bookings:agent_list")
    if not booking.can_transition_to(new_status):
        messages.error(request, "This booking can no longer be changed to that status.")
        return redirect("bookings:agent_list")

    old = booking.get_status_display()
    booking.status = new_status
    booking.save(update_fields=["status", "updated_at"])
    log_activity(
        request.user if booking.agent_id is None else booking.agent,
        Activity.Kind.STATUS_CHANGED,
        f"{booking.reference}: {old} → {booking.get_status_display()} by {request.user.display_name}",
        booking,
    )
    messages.success(request, f"{booking.reference} marked {booking.get_status_display()}.")
    return redirect("bookings:agent_list")

import csv
from datetime import datetime, timedelta

from django.contrib import messages
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import Count, Q, Sum
from django.forms import inlineformset_factory
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from apps.bookings.models import Booking
from apps.services.models import Service

from . import analytics
from .activity import log_activity
from .decorators import client_required, owner_required, staff_required
from .forms import (
    ActivityNoteForm,
    AgentEditForm,
    AgentForm,
    AvailabilityForm,
    ClientSignUpForm,
    ProfileForm,
    StyledPasswordChangeForm,
    TimeOffForm,
)
from .models import Activity, Availability, TimeOff, User

AvailabilityFormSet = inlineformset_factory(
    User, Availability, form=AvailabilityForm, extra=2, can_delete=True
)


# ---------------------------------------------------------------- auth ----
def signup(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")

    if request.method == "POST":
        form = ClientSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome! Your account is ready.")
            return redirect("accounts:dashboard")
    else:
        form = ClientSignUpForm()

    return render(request, "dashboard/signup.html", {"form": form})


@login_required
def dashboard(request):
    """Route each role to the dashboard it owns."""
    if request.user.is_owner:
        return redirect("accounts:owner_dashboard")
    if request.user.is_agent:
        return redirect("accounts:agent_dashboard")
    return redirect("accounts:client_dashboard")


# --------------------------------------------------------------- client ---
@client_required
def client_dashboard(request):
    bookings = Booking.objects.filter(client=request.user).select_related("service", "agent")
    now = timezone.now()
    upcoming = bookings.filter(scheduled_for__gte=now).exclude(
        status=Booking.Status.CANCELLED
    )[:5]

    return render(
        request,
        "dashboard/client_dashboard.html",
        {
            "upcoming": upcoming,
            "next_booking": upcoming.first(),
            "count_upcoming": bookings.filter(scheduled_for__gte=now)
            .exclude(status=Booking.Status.CANCELLED)
            .count(),
            "count_completed": bookings.filter(status=Booking.Status.COMPLETED).count(),
            "count_total": bookings.count(),
            "recent": bookings[:5],
            "trend": analytics.monthly_series(bookings, months=6),
            "status_chart": analytics.status_breakdown(bookings),
            "completion_rate": analytics.completed_rate(bookings),
            "spend": analytics.booking_value(
                bookings, status=Booking.Status.COMPLETED
            ),
        },
    )


# ---------------------------------------------------------------- agent ---
@staff_required
def agent_dashboard(request):
    agent = request.user
    now = timezone.now()
    today = timezone.localdate()
    week_end = now + timedelta(days=7)

    assigned = Booking.objects.filter(agent=agent)
    today_bookings = assigned.filter(scheduled_for__date=today).exclude(
        status=Booking.Status.CANCELLED
    )
    upcoming = (
        assigned.filter(scheduled_for__gte=now)
        .exclude(status=Booking.Status.CANCELLED)
        .select_related("client", "service")[:6]
    )
    trend = analytics.daily_series(assigned, days=14)

    return render(
        request,
        "dashboard/agent_dashboard.html",
        {
            "today_bookings": today_bookings,
            "upcoming": upcoming,
            "count_today": today_bookings.count(),
            "count_week": assigned.filter(
                scheduled_for__gte=now, scheduled_for__lte=week_end
            )
            .exclude(status=Booking.Status.CANCELLED)
            .count(),
            "count_pending": assigned.filter(status=Booking.Status.PENDING).count(),
            "count_completed": assigned.filter(status=Booking.Status.COMPLETED).count(),
            "recent_activity": Activity.objects.filter(user=agent)[:8],
            "availability": Availability.objects.filter(agent=agent),
            "time_off": TimeOff.objects.filter(agent=agent, end_date__gte=today),
            "trend": trend,
            "trend_total": sum(day["value"] for day in trend),
            "status_chart": analytics.status_breakdown(assigned),
            "top_services": analytics.rank_rows(
                assigned.exclude(status=Booking.Status.CANCELLED), limit=4
            ),
            "completion_rate": analytics.completed_rate(assigned),
            "completed_value": analytics.booking_value(
                assigned, status=Booking.Status.COMPLETED
            ),
        },
    )


@staff_required
def agent_schedule(request, pk=None):
    target = request.user
    if request.user.is_owner:
        # Prefer an explicit ?agent= choice, then the URL's pk (owner "Schedule" link).
        target_id = request.GET.get("agent") or pk
        if target_id:
            target = get_object_or_404(
                User, pk=target_id, role__in=[User.Role.AGENT, User.Role.OWNER]
            )

    formset = AvailabilityFormSet(instance=target)
    time_off_form = TimeOffForm()

    if request.method == "POST":
        if "save_schedule" in request.POST:
            formset = AvailabilityFormSet(request.POST, instance=target)
            if formset.is_valid():
                try:
                    with transaction.atomic():
                        formset.save()
                except IntegrityError:
                    messages.error(
                        request,
                        "You already have a window starting at that time on that day.",
                    )
                else:
                    log_activity(
                        request.user,
                        Activity.Kind.SCHEDULE_UPDATED,
                        f"Schedule updated for {target.display_name}",
                    )
                    messages.success(request, "Working hours saved.")
                    url = reverse("accounts:owner_agent_schedule", args=[target.pk]) if request.user.is_owner else request.path
                    return redirect(url)
        elif "add_time_off" in request.POST:
            time_off_form = TimeOffForm(request.POST)
            if time_off_form.is_valid():
                entry = time_off_form.save(commit=False)
                entry.agent = target
                entry.save()
                log_activity(
                    request.user,
                    Activity.Kind.TIME_OFF_ADDED,
                    f"Time off {entry.start_date} – {entry.end_date} for {target.display_name}",
                )
                messages.success(request, "Time off added.")
                return redirect(request.path)

    return render(
        request,
        "dashboard/agent_schedule.html",
        {
            "formset": formset,
            "time_off_form": time_off_form,
            "target": target,
            "time_off": TimeOff.objects.filter(agent=target),
            "agents": User.objects.filter(
                role__in=[User.Role.AGENT, User.Role.OWNER], is_active=True
            ),
        },
    )


@staff_required
def agent_activities(request):
    if request.method == "POST":
        form = ActivityNoteForm(request.POST)
        if form.is_valid():
            log_activity(
                request.user, Activity.Kind.NOTE, form.cleaned_data["message"]
            )
            messages.success(request, "Activity logged.")
            return redirect("accounts:activities")
    else:
        form = ActivityNoteForm()

    activities = Activity.objects.filter(user=request.user).select_related("booking")
    return render(
        request,
        "dashboard/agent_activities.html",
        {"form": form, "activities": activities},
    )


@login_required
def profile(request):
    """Every signed-in user can edit their own details and password."""
    profile_form = ProfileForm(instance=request.user)
    password_form = StyledPasswordChangeForm(request.user)

    if request.method == "POST":
        if "update_profile" in request.POST:
            profile_form = ProfileForm(
                request.POST, request.FILES, instance=request.user
            )
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, "Your profile has been updated.")
                return redirect("accounts:profile")
        elif "change_password" in request.POST:
            password_form = StyledPasswordChangeForm(request.user, request.POST)
            if password_form.is_valid():
                password_form.save()
                update_session_auth_hash(request, request.user)
                messages.success(request, "Your password has been updated.")
                return redirect("accounts:profile")

    return render(
        request,
        "dashboard/profile.html",
        {"profile_form": profile_form, "password_form": password_form},
    )


# ---------------------------------------------------------------- owner ---
@owner_required
def owner_dashboard(request):
    now = timezone.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    bookings = Booking.objects.all()
    trend = analytics.daily_series(bookings, days=14)

    agents = (
        User.objects.filter(role__in=[User.Role.AGENT, User.Role.OWNER], is_active=True)
        .annotate(
            total_bookings=Count("assigned_bookings"),
            open_bookings=Count(
                "assigned_bookings",
                filter=Q(
                    assigned_bookings__status__in=[
                        Booking.Status.PENDING,
                        Booking.Status.CONFIRMED,
                    ]
                ),
            ),
            completed_bookings=Count(
                "assigned_bookings",
                filter=Q(assigned_bookings__status=Booking.Status.COMPLETED),
            ),
        )
        .order_by("-total_bookings", "first_name")
    )

    return render(
        request,
        "dashboard/owner_dashboard.html",
        {
            "agents": agents,
            "agent_count": agents.count(),
            "bookings_total": bookings.count(),
            "bookings_month": bookings.filter(created_at__gte=month_start).count(),
            "count_pending": bookings.filter(status=Booking.Status.PENDING).count(),
            "count_confirmed": bookings.filter(status=Booking.Status.CONFIRMED).count(),
            "count_completed": bookings.filter(status=Booking.Status.COMPLETED).count(),
            "count_cancelled": bookings.filter(status=Booking.Status.CANCELLED).count(),
            "revenue_booked": bookings.exclude(status=Booking.Status.CANCELLED).aggregate(
                total=Sum("price")
            )["total"]
            or 0,
            "recent_bookings": bookings.select_related("client", "agent", "service")[:8],
            "recent_activity": Activity.objects.select_related("user")[:10],
            "clients": User.objects.filter(role=User.Role.CLIENT).count(),
            "trend": trend,
            "trend_total": sum(day["value"] for day in trend),
            "status_chart": analytics.status_breakdown(bookings),
            "top_services": analytics.rank_rows(
                bookings.exclude(status=Booking.Status.CANCELLED), limit=5
            ),
            "completion_rate": analytics.completed_rate(bookings),
            "revenue_completed": analytics.booking_value(
                bookings, status=Booking.Status.COMPLETED
            ),
            "new_clients_month": User.objects.filter(
                role=User.Role.CLIENT, date_joined__gte=month_start
            ).count(),
        },
    )


@owner_required
def owner_agents(request):
    agents = User.objects.filter(role__in=[User.Role.AGENT, User.Role.OWNER]).annotate(
        total_bookings=Count("assigned_bookings"),
        open_bookings=Count(
            "assigned_bookings",
            filter=Q(
                assigned_bookings__status__in=[
                    Booking.Status.PENDING,
                    Booking.Status.CONFIRMED,
                ]
            ),
        ),
    )
    return render(request, "dashboard/owner_agents.html", {"agents": agents})


@owner_required
def owner_agent_create(request):
    if request.method == "POST":
        form = AgentForm(request.POST)
        if form.is_valid():
            agent = form.save()
            log_activity(
                request.user,
                Activity.Kind.NOTE,
                f"Agent account created for {agent.display_name}",
            )
            messages.success(
                request,
                f"Agent {agent.display_name} created. Set their working hours next.",
            )
            return redirect("accounts:owner_agent_schedule", pk=agent.pk)
    else:
        form = AgentForm()

    return render(
        request,
        "dashboard/agent_form.html",
        {"form": form, "title": "Add agent", "is_create": True},
    )


@owner_required
def owner_agent_edit(request, pk):
    agent = get_object_or_404(
        User, pk=pk, role__in=[User.Role.AGENT, User.Role.OWNER]
    )

    if request.method == "POST":
        form = AgentEditForm(request.POST, instance=agent)
        if form.is_valid():
            form.save()
            messages.success(request, "Agent updated.")
            return redirect("accounts:owner_agents")
    else:
        form = AgentEditForm(instance=agent)

    return render(
        request,
        "dashboard/agent_form.html",
        {"form": form, "title": f"Edit {agent.display_name}", "agent": agent, "is_create": False},
    )


@owner_required
def owner_agent_toggle(request, pk):
    """Deactivate/reactivate instead of hard-deleting, to keep booking history."""
    if request.method != "POST":
        return redirect("accounts:owner_agents")

    agent = get_object_or_404(User, pk=pk)
    if agent == request.user:
        messages.error(request, "You cannot deactivate your own account.")
        return redirect("accounts:owner_agents")

    agent.is_active = not agent.is_active
    agent.save(update_fields=["is_active"])
    state = "reactivated" if agent.is_active else "deactivated"
    messages.success(request, f"{agent.display_name} {state}.")
    return redirect("accounts:owner_agents")


@owner_required
def owner_reports(request):
    """Per-agent booking report with date range, filterable and CSV-exportable."""
    today = timezone.localdate()
    default_from = today - timedelta(days=30)
    default_to = today + timedelta(days=30)

    def parse_date(value, fallback):
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except (TypeError, ValueError):
            return fallback

    date_from = parse_date(request.GET.get("from"), default_from)
    date_to = parse_date(request.GET.get("to"), default_to)
    if date_from > date_to:
        date_from, date_to = date_to, date_from

    agent_id = request.GET.get("agent") or ""
    if agent_id and (
        not agent_id.isdigit()
        or not User.objects.filter(
            pk=agent_id, role__in=[User.Role.AGENT, User.Role.OWNER]
        ).exists()
    ):
        agent_id = ""

    status = request.GET.get("status") or ""
    if status not in Booking.Status.values:
        status = ""

    bookings = Booking.objects.select_related("client", "agent", "service")
    bookings = bookings.filter(
        scheduled_for__date__gte=date_from, scheduled_for__date__lte=date_to
    )

    if agent_id:
        bookings = bookings.filter(agent_id=agent_id)
    if status:
        bookings = bookings.filter(status=status)

    summary = (
        bookings.values("agent__id", "agent__first_name", "agent__last_name", "agent__username")
        .annotate(
            total=Count("id"),
            pending=Count("id", filter=Q(status=Booking.Status.PENDING)),
            confirmed=Count("id", filter=Q(status=Booking.Status.CONFIRMED)),
            completed=Count("id", filter=Q(status=Booking.Status.COMPLETED)),
            cancelled=Count("id", filter=Q(status=Booking.Status.CANCELLED)),
            value=Sum("price"),
        )
        .order_by("-total")
    )

    if request.GET.get("export") == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = (
            f'attachment; filename="bookings-{date_from}-to-{date_to}.csv"'
        )
        writer = csv.writer(response)
        writer.writerow(
            ["Reference", "Date", "Client", "Service", "Agent", "Status", "Price"]
        )
        for b in bookings.order_by("scheduled_for"):
            writer.writerow(
                [
                    b.reference,
                    timezone.localtime(b.scheduled_for).strftime("%Y-%m-%d %H:%M"),
                    b.client.display_name,
                    b.service_name,
                    b.agent_name,
                    b.get_status_display(),
                    b.price or "",
                ]
            )
        return response

    return render(
        request,
        "dashboard/owner_reports.html",
        {
            "summary": summary,
            "bookings": bookings.order_by("-scheduled_for")[:200],
            "agents": User.objects.filter(
                role__in=[User.Role.AGENT, User.Role.OWNER]
            ).order_by("first_name"),
            "date_from": date_from,
            "date_to": date_to,
            "selected_agent": agent_id,
            "selected_status": status,
            "status_choices": Booking.Status.choices,
            "agent_rank": analytics.agent_rank(bookings),
            "status_chart": analytics.status_breakdown(bookings),
            "report_total": bookings.count(),
            "report_value": analytics.booking_value(bookings),
            "report_completed_value": analytics.booking_value(
                bookings, status=Booking.Status.COMPLETED
            ),
            "report_completion_rate": analytics.completed_rate(bookings),
        },
    )

from datetime import datetime, timedelta

from django.db import IntegrityError, transaction
from django.db.models import Count, Q, Sum
from django.utils import timezone
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.activity import log_activity
from apps.accounts.models import Activity, Availability, TimeOff, User
from apps.bookings.models import Booking
from apps.bookings.slots import available_slots
from apps.services.models import Service

from .permissions import IsClient, IsOwner, IsStaff
from .serializers import (
    ActivitySerializer,
    AgentReportSerializer,
    AgentSerializer,
    AvailabilitySerializer,
    BookingCreateSerializer,
    BookingSerializer,
    RegisterSerializer,
    ServiceSerializer,
    TimeOffSerializer,
    UserSerializer,
)


class RegisterView(APIView):
    permission_classes = [AllowAny]
    throttle_scope = "auth"

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user, context={"request": request}).data, status=201)


class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user, context={"request": request}).data)


class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Service.objects.filter(is_active=True)
    serializer_class = ServiceSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"


class AgentViewSet(viewsets.ReadOnlyModelViewSet):
    """Public directory of agents, filterable by the service a client wants."""

    serializer_class = AgentSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = (
            User.objects.filter(
                is_active=True, role__in=[User.Role.AGENT, User.Role.OWNER]
            )
            .prefetch_related("services")
            .distinct()
            .order_by("first_name", "username")
        )
        service = self.request.query_params.get("service")
        if service:
            if str(service).isdigit():
                qs = qs.filter(services__id=service)
            else:
                qs = qs.filter(services__slug=service)
        return qs

    @action(detail=True, methods=["get"])
    def slots(self, request, pk=None):
        agent = self.get_object()
        service_id = request.query_params.get("service")
        date_str = request.query_params.get("date")

        service = Service.objects.filter(pk=service_id).first() if service_id else None
        if not date_str:
            return Response({"detail": "date (YYYY-MM-DD) is required."}, status=400)
        try:
            day = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            return Response({"detail": "date must be YYYY-MM-DD."}, status=400)

        slots = available_slots(agent, service, day)
        return Response(
            {
                "date": day.isoformat(),
                "slots": [timezone.localtime(s).isoformat() for s in slots],
            }
        )


class BookingViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    lookup_field = "reference"

    def get_permissions(self):
        if self.action == "create":
            return [IsClient()]
        if self.action in {"cancel", "set_status"}:
            return [IsAuthenticated()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = Booking.objects.select_related("client", "agent", "service")
        if user.is_owner:
            return qs
        if user.can_act_as_agent:
            return qs.filter(agent=user)
        return qs.filter(client=user)

    def get_serializer_class(self):
        if self.action == "create":
            return BookingCreateSerializer
        return BookingSerializer

    def create(self, request, *args, **kwargs):
        serializer = BookingCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()
        return Response(
            BookingSerializer(booking, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"])
    def cancel(self, request, reference=None):
        booking = self.get_object()
        if not booking.can_cancel(request.user):
            return Response({"detail": "This booking cannot be cancelled."}, status=403)

        old = booking.get_status_display()
        booking.status = Booking.Status.CANCELLED
        booking.save(update_fields=["status", "updated_at"])
        if booking.agent_id:
            log_activity(
                booking.agent,
                Activity.Kind.STATUS_CHANGED,
                f"{booking.reference}: {old} → Cancelled by {request.user.display_name}",
                booking,
            )
        return Response(BookingSerializer(booking, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="status")
    def set_status(self, request, reference=None):
        booking = self.get_object()
        if not booking.can_be_managed_by(request.user):
            return Response({"detail": "You cannot manage this booking."}, status=403)

        new_status = request.data.get("status")
        if new_status not in Booking.Status.values:
            return Response({"detail": "Unknown status."}, status=400)

        old = booking.get_status_display()
        booking.status = new_status
        booking.save(update_fields=["status", "updated_at"])
        log_activity(
            request.user,
            Activity.Kind.STATUS_CHANGED,
            f"{booking.reference}: {old} → {booking.get_status_display()} by {request.user.display_name}",
            booking,
        )
        return Response(BookingSerializer(booking, context={"request": request}).data)


class AvailabilityViewSet(viewsets.ModelViewSet):
    serializer_class = AvailabilitySerializer
    permission_classes = [IsStaff]
    pagination_class = None

    def _target(self):
        """Own schedule by default; owners may manage any agent via ?agent=."""
        user = self.request.user
        agent_id = self.request.query_params.get("agent")
        if user.is_owner and agent_id:
            return User.objects.filter(pk=agent_id).first() or user
        return user

    def get_queryset(self):
        return Availability.objects.filter(agent=self._target())

    def perform_create(self, serializer):
        try:
            with transaction.atomic():
                serializer.save(agent=self._target())
        except IntegrityError:
            raise ValidationError(
                {"start_time": "A window starting at that time already exists."}
            )

    def perform_destroy(self, instance):
        if instance.agent_id != self.request.user.id and not self.request.user.is_owner:
            raise PermissionDenied("You cannot delete another agent's availability.")
        instance.delete()


class TimeOffViewSet(viewsets.ModelViewSet):
    serializer_class = TimeOffSerializer
    permission_classes = [IsStaff]
    pagination_class = None

    def get_queryset(self):
        return TimeOff.objects.filter(agent=self.request.user)

    def perform_create(self, serializer):
        serializer.save(agent=self.request.user)


class ActivityViewSet(
    mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet
):
    serializer_class = ActivitySerializer
    permission_classes = [IsStaff]

    def get_queryset(self):
        user = self.request.user
        if user.is_owner and self.request.query_params.get("agent"):
            return Activity.objects.filter(user_id=self.request.query_params["agent"])
        return Activity.objects.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user, kind=Activity.Kind.NOTE
        )


class OwnerAgentListView(APIView):
    permission_classes = [IsOwner]

    def get(self, request):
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
            .prefetch_related("services")
            .order_by("-total_bookings")
        )

        data = []
        for agent in agents:
            row = AgentSerializer(agent, context={"request": request}).data
            row.update(
                {
                    "total_bookings": agent.total_bookings,
                    "open_bookings": agent.open_bookings,
                    "completed_bookings": agent.completed_bookings,
                }
            )
            data.append(row)
        return Response(data)


class OwnerReportView(APIView):
    permission_classes = [IsOwner]

    def get(self, request):
        today = timezone.localdate()
        date_from = request.query_params.get("from") or (
            today - timedelta(days=30)
        ).isoformat()
        date_to = request.query_params.get("to") or (
            today + timedelta(days=30)
        ).isoformat()

        bookings = Booking.objects.filter(
            scheduled_for__date__gte=date_from, scheduled_for__date__lte=date_to
        )
        if request.query_params.get("agent"):
            bookings = bookings.filter(agent_id=request.query_params["agent"])

        summary = (
            bookings.values(
                "agent__id", "agent__first_name", "agent__last_name", "agent__username"
            )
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

        rows = [
            {
                "agent_id": row["agent__id"],
                "name": " ".join(
                    filter(
                        None,
                        [row["agent__first_name"], row["agent__last_name"]],
                    )
                )
                or row["agent__username"],
                "total": row["total"],
                "pending": row["pending"],
                "confirmed": row["confirmed"],
                "completed": row["completed"],
                "cancelled": row["cancelled"],
                "value": row["value"],
            }
            for row in summary
        ]

        serializer = AgentReportSerializer(rows, many=True)
        return Response({"from": date_from, "to": date_to, "agents": serializer.data})

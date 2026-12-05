from django.utils import timezone
from rest_framework import serializers

from apps.accounts.models import Activity, Availability, TimeOff, User
from apps.bookings.models import Booking
from apps.bookings.slots import available_slots
from apps.services.models import Service


class UserSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="display_name", read_only=True)
    role_label = serializers.CharField(source="get_role_display", read_only=True)
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "username", "name", "role", "role_label", "email", "phone", "avatar", "bio")
        read_only_fields = fields

    def get_avatar(self, obj):
        if not obj.avatar:
            return None
        request = self.context.get("request")
        url = obj.avatar.url
        return request.build_absolute_uri(url) if request else url


class RegisterSerializer(serializers.ModelSerializer):
    """Public registration. Role is never taken from the request."""

    password = serializers.CharField(write_only=True, min_length=8, style={"input_type": "password"})
    password2 = serializers.CharField(write_only=True, style={"input_type": "password"})

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "phone", "password", "password2")

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password2"):
            raise serializers.ValidationError({"password2": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(
            **validated_data, role=User.Role.CLIENT, password=password
        )


class ServiceSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    agent_count = serializers.SerializerMethodField()

    class Meta:
        model = Service
        fields = (
            "id", "title", "slug", "summary", "description", "icon",
            "price_from", "duration_minutes", "image", "agent_count",
        )

    def get_image(self, obj):
        if not obj.image:
            return None
        request = self.context.get("request")
        url = obj.image.url
        return request.build_absolute_uri(url) if request else url

    def get_agent_count(self, obj):
        return obj.agents.filter(is_active=True).count()


class AgentSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="display_name", read_only=True)
    avatar = serializers.SerializerMethodField()
    services = ServiceSerializer(many=True, read_only=True)
    service_names = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "username", "name", "bio", "avatar", "services", "service_names")
        read_only_fields = fields

    def get_avatar(self, obj):
        if not obj.avatar:
            return None
        request = self.context.get("request")
        url = obj.avatar.url
        return request.build_absolute_uri(url) if request else url

    def get_service_names(self, obj):
        return [s.title for s in obj.services.all()]


class BookingSerializer(serializers.ModelSerializer):
    service_id = serializers.IntegerField(source="service.id", read_only=True, allow_null=True)
    agent_id = serializers.IntegerField(source="agent.id", read_only=True, allow_null=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    client_name = serializers.CharField(source="client.display_name", read_only=True)
    agent_name = serializers.CharField(read_only=True)
    can_cancel = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = (
            "reference", "service_id", "service_name", "agent_id", "agent_name",
            "client_name", "scheduled_for", "duration_minutes", "status",
            "status_label", "price", "notes", "created_at", "can_cancel",
        )
        read_only_fields = fields

    def get_can_cancel(self, obj):
        request = self.context.get("request")
        return bool(request and request.user.is_authenticated and obj.can_cancel(request.user))


class BookingCreateSerializer(serializers.Serializer):
    service = serializers.PrimaryKeyRelatedField(
        queryset=Service.objects.filter(is_active=True)
    )
    agent = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(
            is_active=True, role__in=[User.Role.AGENT, User.Role.OWNER]
        )
    )
    scheduled_for = serializers.DateTimeField()
    notes = serializers.CharField(required=False, allow_blank=True, default="")

    def validate(self, attrs):
        service, agent = attrs["service"], attrs["agent"]

        if not agent.services.filter(pk=service.pk).exists():
            raise serializers.ValidationError(
                {"agent": "This agent does not offer the selected service."}
            )

        day = timezone.localdate(attrs["scheduled_for"])
        valid = available_slots(agent, service, day)
        if attrs["scheduled_for"] not in valid:
            raise serializers.ValidationError(
                {"scheduled_for": "That slot is not available. Fetch slots and try again."}
            )
        return attrs

    def create(self, validated_data):
        client = self.context["request"].user
        booking = Booking.objects.create(
            client=client,
            service=validated_data["service"],
            agent=validated_data["agent"],
            scheduled_for=validated_data["scheduled_for"],
            notes=validated_data.get("notes", ""),
            duration_minutes=validated_data["service"].duration_minutes,
        )
        Activity.objects.create(
            user=booking.agent,
            kind=Activity.Kind.BOOKING_CREATED,
            message=f"New booking {booking.reference} from {client.display_name}",
            booking=booking,
        )
        return booking


class AvailabilitySerializer(serializers.ModelSerializer):
    weekday_label = serializers.CharField(source="get_weekday_display", read_only=True)

    class Meta:
        model = Availability
        fields = ("id", "weekday", "weekday_label", "start_time", "end_time", "is_active")
        read_only_fields = ("id", "weekday_label")

    def validate(self, attrs):
        start = attrs.get("start_time", getattr(self.instance, "start_time", None))
        end = attrs.get("end_time", getattr(self.instance, "end_time", None))
        if start and end and start >= end:
            raise serializers.ValidationError({"end_time": "End time must be after start time."})
        return attrs


class TimeOffSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimeOff
        fields = ("id", "start_date", "end_date", "reason")
        read_only_fields = ("id",)

    def validate(self, attrs):
        start = attrs.get("start_date")
        end = attrs.get("end_date")
        if start and end and start > end:
            raise serializers.ValidationError({"end_date": "End date must be on or after start."})
        return attrs


class ActivitySerializer(serializers.ModelSerializer):
    kind_label = serializers.CharField(source="get_kind_display", read_only=True)
    booking_reference = serializers.CharField(source="booking.reference", read_only=True, allow_null=True)

    class Meta:
        model = Activity
        fields = ("id", "kind", "kind_label", "message", "booking_reference", "created_at")
        read_only_fields = ("id", "kind", "kind_label", "booking_reference", "created_at")


class AgentReportSerializer(serializers.Serializer):
    agent_id = serializers.IntegerField()
    name = serializers.CharField()
    total = serializers.IntegerField()
    pending = serializers.IntegerField()
    confirmed = serializers.IntegerField()
    completed = serializers.IntegerField()
    cancelled = serializers.IntegerField()
    value = serializers.DecimalField(max_digits=12, decimal_places=2, allow_null=True)

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.templatetags.static import static
from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.accounts.models import Activity, Availability, TimeOff, User
from apps.bookings.models import Booking
from apps.bookings.slots import available_slots
from apps.core.models import Highlight
from apps.enquiries.models import Enquiry
from apps.services.models import Service
from apps.siteconfig.models import Contact, Location, SiteSettings


def _validate_password(value, user):
    try:
        validate_password(value, user=user)
    except DjangoValidationError as error:
        raise serializers.ValidationError(error.messages) from error


class UserSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="display_name", read_only=True)
    role_label = serializers.CharField(source="get_role_display", read_only=True)
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "name",
            "first_name",
            "last_name",
            "role",
            "role_label",
            "email",
            "phone",
            "avatar",
            "bio",
        )
        read_only_fields = fields

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_avatar(self, obj):
        if not obj.avatar:
            return None
        request = self.context.get("request")
        url = obj.avatar.url
        return request.build_absolute_uri(url) if request else url


class ProfileUpdateSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=False, allow_blank=False)

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "phone", "bio")

    def get_fields(self):
        fields = super().get_fields()
        if self.instance and not self.instance.can_act_as_agent:
            fields.pop("bio")
        return fields

    def validate_email(self, value):
        value = value.strip().lower()
        taken = User.objects.filter(email__iexact=value).exclude(
            pk=self.instance.pk
        )
        if taken.exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )
        return value


class PasswordChangeSerializer(serializers.Serializer):
    """Authenticated password change used by the mobile client."""

    old_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password1 = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password2 = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Your current password is incorrect.")
        return value

    def validate(self, attrs):
        if attrs["new_password1"] != attrs["new_password2"]:
            raise serializers.ValidationError(
                {"new_password2": "The passwords do not match."}
            )
        _validate_password(attrs["new_password1"], self.context["request"].user)
        return attrs

    def save(self, **kwargs):
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password1"])
        user.save(update_fields=["password"])
        return user


class RegisterSerializer(serializers.ModelSerializer):
    """Public registration. Role is never taken from the request."""

    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, style={"input_type": "password"})
    password2 = serializers.CharField(write_only=True, style={"input_type": "password"})

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "phone", "password", "password2")

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def validate_password(self, value):
        user = User(
            username=self.initial_data.get("username", ""),
            first_name=self.initial_data.get("first_name", ""),
            last_name=self.initial_data.get("last_name", ""),
            email=self.initial_data.get("email", ""),
        )
        _validate_password(value, user)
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


class ContactSerializer(serializers.ModelSerializer):
    link = serializers.CharField(read_only=True)
    is_whatsapp_link = serializers.BooleanField(read_only=True)

    class Meta:
        model = Contact
        fields = ("kind", "label", "value", "link", "is_whatsapp_link")


class LocationSerializer(serializers.ModelSerializer):
    single_line = serializers.CharField(read_only=True)

    class Meta:
        model = Location
        fields = ("label", "address", "city", "country", "maps_url", "single_line")


class HighlightSerializer(serializers.ModelSerializer):
    class Meta:
        model = Highlight
        fields = ("title", "description", "icon")


class PublicSiteSerializer(serializers.ModelSerializer):
    logo = serializers.SerializerMethodField()
    hero_image = serializers.SerializerMethodField()
    pillars = serializers.ListField(
        source="pillar_list",
        child=serializers.CharField(),
        read_only=True,
    )
    social_links = serializers.ListField(
        child=serializers.DictField(),
        read_only=True,
    )
    contacts = serializers.SerializerMethodField()
    locations = serializers.SerializerMethodField()
    highlights = serializers.SerializerMethodField()
    service_count = serializers.SerializerMethodField()
    agent_count = serializers.SerializerMethodField()

    class Meta:
        model = SiteSettings
        fields = (
            "business_name",
            "tagline",
            "short_description",
            "motto",
            "pillars",
            "logo",
            "hero_image",
            "primary_color",
            "accent_color",
            "surface_color",
            "text_color",
            "currency",
            "opening_hours",
            "social_links",
            "contacts",
            "locations",
            "highlights",
            "service_count",
            "agent_count",
        )

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_logo(self, obj):
        if not obj.logo:
            return None
        request = self.context.get("request")
        return request.build_absolute_uri(obj.logo.url) if request else obj.logo.url

    @extend_schema_field(serializers.CharField())
    def get_hero_image(self, obj):
        url = static("img/flyer.jpeg")
        request = self.context.get("request")
        return request.build_absolute_uri(url) if request else url

    @extend_schema_field(ContactSerializer(many=True))
    def get_contacts(self, obj):
        contacts = Contact.objects.filter(is_active=True)
        return ContactSerializer(contacts, many=True).data

    @extend_schema_field(LocationSerializer(many=True))
    def get_locations(self, obj):
        locations = Location.objects.filter(is_active=True)
        return LocationSerializer(locations, many=True).data

    @extend_schema_field(HighlightSerializer(many=True))
    def get_highlights(self, obj):
        highlights = Highlight.objects.filter(is_active=True)
        return HighlightSerializer(highlights, many=True).data

    @extend_schema_field(serializers.IntegerField())
    def get_service_count(self, obj):
        return Service.objects.filter(is_active=True).count()

    @extend_schema_field(serializers.IntegerField())
    def get_agent_count(self, obj):
        return User.objects.filter(
            is_active=True, role__in=[User.Role.AGENT, User.Role.OWNER]
        ).count()


class EnquiryCreateSerializer(serializers.ModelSerializer):
    source = serializers.ChoiceField(
        choices=Enquiry.Source.choices,
        required=False,
        default=Enquiry.Source.CONTACT,
    )

    class Meta:
        model = Enquiry
        fields = ("name", "email", "phone", "service", "message", "source")

    def validate_email(self, value):
        return value.strip().lower()


class EnquiryReceiptSerializer(serializers.Serializer):
    detail = serializers.CharField()


class OwnerAgentResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
    name = serializers.CharField()
    first_name = serializers.CharField(allow_blank=True)
    last_name = serializers.CharField(allow_blank=True)
    email = serializers.EmailField(allow_blank=True)
    phone = serializers.CharField(allow_blank=True)
    bio = serializers.CharField(allow_blank=True)
    services = serializers.ListField(child=serializers.IntegerField())
    is_active = serializers.BooleanField()


class OwnerAgentSummarySerializer(OwnerAgentResponseSerializer):
    service_names = serializers.ListField(child=serializers.CharField())
    total_bookings = serializers.IntegerField()
    open_bookings = serializers.IntegerField()
    completed_bookings = serializers.IntegerField()


class ServiceSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    agent_count = serializers.SerializerMethodField()

    class Meta:
        model = Service
        fields = (
            "id", "title", "slug", "summary", "description", "icon",
            "price_from", "duration_minutes", "image", "agent_count",
            "is_featured",
        )

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_image(self, obj):
        if not obj.image:
            return None
        request = self.context.get("request")
        url = obj.image.url
        return request.build_absolute_uri(url) if request else url

    @extend_schema_field(serializers.IntegerField())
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

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_avatar(self, obj):
        if not obj.avatar:
            return None
        request = self.context.get("request")
        url = obj.avatar.url
        return request.build_absolute_uri(url) if request else url

    @extend_schema_field(serializers.ListField(child=serializers.CharField()))
    def get_service_names(self, obj):
        return [s.title for s in obj.services.all()]


class BookingSerializer(serializers.ModelSerializer):
    service_id = serializers.IntegerField(source="service.id", read_only=True, allow_null=True)
    agent_id = serializers.IntegerField(source="agent.id", read_only=True, allow_null=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    client_name = serializers.CharField(source="client.display_name", read_only=True)
    client_phone = serializers.CharField(source="client.phone", read_only=True)
    client_whatsapp_href = serializers.CharField(
        source="client.whatsapp_href", read_only=True
    )
    agent_name = serializers.CharField(read_only=True)
    agent_phone = serializers.CharField(
        source="agent.phone", read_only=True, allow_null=True
    )
    agent_whatsapp_href = serializers.CharField(
        source="agent.whatsapp_href", read_only=True, allow_null=True
    )
    can_cancel = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = (
            "reference", "service_id", "service_name", "agent_id", "agent_name",
            "agent_phone", "agent_whatsapp_href", "client_name", "client_phone",
            "client_whatsapp_href", "scheduled_for", "duration_minutes", "status",
            "status_label", "price", "notes", "created_at", "can_cancel",
        )
        read_only_fields = fields

    @extend_schema_field(serializers.BooleanField())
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
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None))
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


class OwnerAgentCreateSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    services = serializers.PrimaryKeyRelatedField(
        queryset=Service.objects.filter(is_active=True),
        many=True,
        required=False,
    )
    password = serializers.CharField(write_only=True, style={"input_type": "password"})
    password2 = serializers.CharField(write_only=True, style={"input_type": "password"})

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
            "bio",
            "services",
            "password",
            "password2",
        )

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )
        return value

    def validate_password(self, value):
        user = User(
            username=self.initial_data.get("username", ""),
            first_name=self.initial_data.get("first_name", ""),
            last_name=self.initial_data.get("last_name", ""),
            email=self.initial_data.get("email", ""),
        )
        _validate_password(value, user)
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password2"):
            raise serializers.ValidationError({"password2": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        services = validated_data.pop("services", [])
        agent = User.objects.create_user(
            **validated_data,
            role=User.Role.AGENT,
            password=password,
        )
        agent.services.set(services)
        return agent


class OwnerAgentUpdateSerializer(serializers.ModelSerializer):
    services = serializers.PrimaryKeyRelatedField(
        queryset=Service.objects.all(),
        many=True,
        required=False,
    )

    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "email",
            "phone",
            "bio",
            "services",
            "is_active",
        )

    def validate_email(self, value):
        value = value.strip().lower()
        taken = User.objects.filter(email__iexact=value).exclude(
            pk=self.instance.pk
        )
        if taken.exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )
        return value

from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import views

router = DefaultRouter()
router.register("services", views.ServiceViewSet, basename="service")
router.register("agents", views.AgentViewSet, basename="agent")
router.register("bookings", views.BookingViewSet, basename="booking")
router.register("agent/schedule", views.AvailabilityViewSet, basename="availability")
router.register("agent/time-off", views.TimeOffViewSet, basename="time-off")
router.register("agent/activities", views.ActivityViewSet, basename="activity")

app_name = "api"

urlpatterns = [
    path("auth/register/", views.RegisterView.as_view(), name="register"),
    path("auth/token/", TokenObtainPairView.as_view(), name="token"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/password/", views.PasswordChangeView.as_view(), name="password_change"),
    path("site/", views.PublicSiteView.as_view(), name="site"),
    path("enquiries/", views.EnquiryCreateView.as_view(), name="enquiry_create"),
    path("me/", views.MeView.as_view(), name="me"),
    path("owner/agents/", views.OwnerAgentListView.as_view(), name="owner_agents"),
    path(
        "owner/agents/<int:pk>/",
        views.OwnerAgentDetailView.as_view(),
        name="owner_agent_detail",
    ),
    path("owner/reports/", views.OwnerReportView.as_view(), name="owner_reports"),
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="api:schema"), name="docs"),
    path("", include(router.urls)),
]

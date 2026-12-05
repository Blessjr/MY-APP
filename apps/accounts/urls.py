from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import PortalLoginForm

app_name = "accounts"

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="dashboard/login.html",
            authentication_form=PortalLoginForm,
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profile/", views.profile, name="profile"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/client/", views.client_dashboard, name="client_dashboard"),
    path("dashboard/agent/", views.agent_dashboard, name="agent_dashboard"),
    path("dashboard/agent/schedule/", views.agent_schedule, name="schedule"),
    path("dashboard/agent/activities/", views.agent_activities, name="activities"),
    path("dashboard/owner/", views.owner_dashboard, name="owner_dashboard"),
    path("dashboard/owner/agents/", views.owner_agents, name="owner_agents"),
    path("dashboard/owner/agents/new/", views.owner_agent_create, name="owner_agent_create"),
    path("dashboard/owner/agents/<int:pk>/edit/", views.owner_agent_edit, name="owner_agent_edit"),
    path("dashboard/owner/agents/<int:pk>/schedule/", views.agent_schedule, name="owner_agent_schedule"),
    path("dashboard/owner/agents/<int:pk>/toggle/", views.owner_agent_toggle, name="owner_agent_toggle"),
    path("dashboard/owner/reports/", views.owner_reports, name="owner_reports"),
]

from django.urls import path

from . import views

app_name = "bookings"

urlpatterns = [
    path("new/", views.booking_new, name="new"),
    path("mine/", views.my_bookings, name="mine"),
    path("slots/", views.slots_json, name="slots"),
    path("staff/", views.agent_bookings, name="agent_list"),
    path("<str:reference>/cancel/", views.booking_cancel, name="cancel"),
    path("<str:reference>/status/", views.booking_set_status, name="set_status"),
]

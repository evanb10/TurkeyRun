from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .devices import place_not_required

admin.site.site_header = "TurkeyRun admin"
admin.site.site_title = "TurkeyRun admin"

urlpatterns = [
    path("", views.home, name="home"),
    path("device/", views.choose_place, name="device_place"),
    path("healthz", views.healthz, name="healthz"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", place_not_required(auth_views.LogoutView.as_view()), name="logout"),
    # Menu pages. Placeholders until their build step (see docs/poc-plan.md, section 8).
    path("orders/new/", views.coming_soon, {"title": "New Order", "step": 2}, name="order_new"),
    path("orders/", views.coming_soon, {"title": "Orders", "step": 2}, name="orders"),
    path("runner/", views.coming_soon, {"title": "Runner Queue", "step": 3}, name="runner_queue"),
    path("inventory/", views.coming_soon, {"title": "Inventory", "step": 4}, name="inventory"),
    path("history/", views.coming_soon, {"title": "History", "step": 5}, name="history"),
    path("admin/", admin.site.urls),
]

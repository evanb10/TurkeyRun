from django.contrib.auth.decorators import login_not_required
from django.db import connection
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from .devices import ACCOUNT_PLACES, Place, place_not_required, set_place


def home(request):
    """Open the page each place uses most: the queue in the Turkey tent, Orders elsewhere."""
    if request.device_place == Place.TURKEY_TENT:
        return redirect("runner_queue")
    return redirect("orders")


@place_not_required
def choose_place(request):
    """Let this device say where it is. Shown once, then remembered."""
    next_url = request.POST.get("next") or request.GET.get("next") or ""
    if not url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        next_url = ""

    if request.method == "POST":
        place = request.POST.get("place")
        if place not in Place.values:
            return HttpResponseBadRequest("Unknown place.")
        response = redirect(next_url or "home")
        set_place(response, place)
        return response

    return render(
        request,
        "device_place.html",
        {
            "title": "Where is this device?",
            "places": Place.choices,
            "current": request.device_place,
            "suggested": ACCOUNT_PLACES.get(request.user.get_username()),
            "next": next_url,
        },
    )


@login_not_required
@place_not_required
@never_cache
@require_GET
def healthz(request):
    """For Docker's health check: the app is up and the database answers."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return HttpResponse("ok", content_type="text/plain")


def coming_soon(request, title, step):
    """Placeholder for menu pages that later build steps fill in."""
    return render(request, "coming_soon.html", {"title": title, "step": step})

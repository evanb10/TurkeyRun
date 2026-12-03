"""Which place a device is at: Store, TPT, Turkey tent or Office.

Each iPad chooses its place once. The choice is kept in a signed cookie, so it
belongs to the device rather than to the login, and survives logging out and
back in. Every page except a few (login, the place picker, health check,
admin) needs it, so later steps can record *where* each action happened.
"""

from urllib.parse import urlencode

from django.db import models
from django.shortcuts import redirect
from django.urls import reverse

COOKIE_NAME = "turkeyrun_place"
COOKIE_SALT = "turkeyrun.device-place"
COOKIE_MAX_AGE = 60 * 60 * 24 * 400  # 400 days, the most browsers allow


class Place(models.TextChoices):
    STORE = "store", "Store"
    TPT = "tpt", "TPT"
    TURKEY_TENT = "turkey_tent", "Turkey tent"
    OFFICE = "office", "Office"


# One login per device. The place each account normally sits at is only a
# suggestion on the picker page; the device's own choice wins.
ACCOUNT_PLACES = {
    "store": Place.STORE,
    "tpt": Place.TPT,
    "tent": Place.TURKEY_TENT,
    "office": Place.OFFICE,
}


def get_place(request):
    """The device's place, or None if it hasn't chosen one (or the cookie was tampered with)."""
    value = request.get_signed_cookie(COOKIE_NAME, default=None, salt=COOKIE_SALT)
    if value in Place.values:
        return Place(value)
    return None


def set_place(response, place):
    response.set_signed_cookie(
        COOKIE_NAME,
        Place(place).value,
        salt=COOKIE_SALT,
        max_age=COOKIE_MAX_AGE,
        httponly=True,
        samesite="Lax",
    )


def place_not_required(view_func):
    """Mark a view that works before the device has chosen its place."""
    view_func.place_not_required = True
    return view_func


class DevicePlaceMiddleware:
    """Set request.device_place and send devices without one to the picker."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.device_place = get_place(request)
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        if request.device_place is not None:
            return None
        if not request.user.is_authenticated:
            return None  # the login page comes first
        if getattr(view_func, "place_not_required", False):
            return None
        if getattr(view_func, "login_required", True) is False:
            return None  # public views such as login and the health check
        if request.path.startswith(reverse("admin:index")):
            return None  # Django admin is for the office and doesn't need a place
        query = urlencode({"next": request.get_full_path()})
        return redirect(f"{reverse('device_place')}?{query}")


def device_place(request):
    """Template context: the device's place, for the top bar and menu."""
    return {"device_place": getattr(request, "device_place", None)}

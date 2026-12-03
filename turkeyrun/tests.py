from django.contrib.auth import get_user_model
from django.core import signing
from django.test import TestCase
from django.urls import reverse

from turkeyrun.devices import COOKIE_NAME, COOKIE_SALT, Place

MENU_PAGES = ["order_new", "orders", "runner_queue", "inventory", "history"]


class DeviceTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.tpt = User.objects.create_user("tpt", password="x-long-test-password")
        cls.office = User.objects.create_user(
            "office", password="x-long-test-password", is_staff=True, is_superuser=True
        )

    def pick(self, place):
        return self.client.post(reverse("device_place"), {"place": place})


class LoginTests(DeviceTestCase):
    def test_every_menu_page_needs_a_login(self):
        for name in ["home", "device_place", *MENU_PAGES]:
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 302, name)
            self.assertTrue(response.url.startswith(reverse("login")), name)

    def test_login_page_and_health_check_are_public(self):
        self.assertEqual(self.client.get(reverse("login")).status_code, 200)
        response = self.client.get(reverse("healthz"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"ok")

    def test_logout(self):
        self.client.force_login(self.tpt)
        self.pick(Place.TPT)
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("login"))
        self.assertEqual(self.client.get(reverse("orders")).status_code, 302)


class DevicePlaceTests(DeviceTestCase):
    def setUp(self):
        self.client.force_login(self.tpt)

    def test_device_without_a_place_is_sent_to_the_picker(self):
        response = self.client.get(reverse("orders"))
        self.assertRedirects(response, f"{reverse('device_place')}?next=%2Forders%2F")

    def test_picker_suggests_the_place_for_this_login(self):
        response = self.client.get(reverse("device_place"))
        self.assertContains(response, "suggested for this login")
        self.assertEqual(response.context["suggested"], Place.TPT)

    def test_picking_a_place_sets_a_long_lived_signed_cookie(self):
        response = self.client.post(reverse("device_place"), {"place": "tpt", "next": "/inventory/"})
        self.assertRedirects(response, reverse("inventory"))
        cookie = response.cookies[COOKIE_NAME]
        self.assertTrue(cookie["httponly"])
        self.assertGreaterEqual(int(cookie["max-age"]), 60 * 60 * 24 * 365)
        self.assertContains(self.client.get(reverse("orders")), "This device: TPT")

    def test_place_survives_logging_out_and_in_again(self):
        self.pick(Place.TPT)
        self.client.post(reverse("logout"))
        self.client.force_login(self.tpt)
        self.assertEqual(self.client.get(reverse("orders")).status_code, 200)

    def test_unknown_place_is_refused(self):
        self.assertEqual(self.pick("barn").status_code, 400)

    def test_next_must_stay_on_this_site(self):
        response = self.client.post(reverse("device_place"), {"place": "tpt", "next": "https://example.com/"})
        self.assertRedirects(response, reverse("home"), fetch_redirect_response=False)

    def test_tampered_cookie_is_ignored(self):
        self.client.cookies[COOKIE_NAME] = "turkey_tent"  # not signed
        self.assertEqual(self.client.get(reverse("orders")).status_code, 302)
        self.client.cookies[COOKIE_NAME] = signing.get_cookie_signer(salt=COOKIE_SALT + "x").sign("tpt")
        self.assertEqual(self.client.get(reverse("orders")).status_code, 302)

    def test_home_opens_the_page_each_place_uses_most(self):
        self.pick(Place.TURKEY_TENT)
        self.assertRedirects(self.client.get(reverse("home")), reverse("runner_queue"))
        for place in (Place.STORE, Place.TPT, Place.OFFICE):
            self.pick(place)
            self.assertRedirects(self.client.get(reverse("home")), reverse("orders"))


class MenuTests(DeviceTestCase):
    def test_menu_lists_the_five_pages_and_marks_the_current_one(self):
        self.client.force_login(self.tpt)
        self.pick(Place.TPT)
        response = self.client.get(reverse("inventory"))
        for name in MENU_PAGES:
            self.assertContains(response, f'href="{reverse(name)}"')
        self.assertContains(response, f'href="{reverse("inventory")}" aria-current="page"')
        self.assertContains(response, "build step 4")
        self.assertNotContains(response, reverse("admin:index"))  # tpt isn't an admin

    def test_office_sees_the_admin_link_and_can_open_admin(self):
        self.client.force_login(self.office)
        self.pick(Place.OFFICE)
        self.assertContains(self.client.get(reverse("orders")), reverse("admin:index"))
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)

    def test_admin_does_not_need_a_device_place(self):
        self.client.force_login(self.office)
        self.assertEqual(self.client.get(reverse("admin:orders_item_changelist")).status_code, 200)

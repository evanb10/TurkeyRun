import os
from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

PASSWORD = "barn-door-gravy-42"


class CreateDeviceAccountsTests(TestCase):
    def run_command(self, *args, password=PASSWORD):
        out = StringIO()
        with mock.patch.dict(os.environ, {"TURKEYRUN_DEVICE_PASSWORD": password}):
            call_command("create_device_accounts", "--noinput", *args, stdout=out)
        return out.getvalue()

    def test_creates_the_four_device_logins(self):
        self.run_command()
        users = {u.username: u for u in get_user_model().objects.all()}
        self.assertEqual(set(users), {"store", "tpt", "tent", "office"})
        for user in users.values():
            self.assertTrue(user.check_password(PASSWORD))
        self.assertTrue(users["office"].is_staff and users["office"].is_superuser)
        for name in ("store", "tpt", "tent"):
            self.assertFalse(users[name].is_staff or users[name].is_superuser)

    def test_existing_accounts_are_left_alone(self):
        self.run_command()
        output = self.run_command(password="another-long-passphrase")
        self.assertIn("already exists", output)
        self.assertTrue(get_user_model().objects.get(username="tpt").check_password(PASSWORD))

    def test_reset_passwords(self):
        self.run_command()
        self.run_command("--reset-passwords", password="another-long-passphrase")
        self.assertTrue(get_user_model().objects.get(username="tpt").check_password("another-long-passphrase"))

    def test_weak_password_is_refused(self):
        with self.assertRaises(CommandError):
            self.run_command(password="12345")
        self.assertFalse(get_user_model().objects.exists())

    def test_noinput_without_password_is_refused(self):
        with mock.patch.dict(os.environ, {}, clear=True), self.assertRaises(CommandError):
            call_command("create_device_accounts", "--noinput", stdout=StringIO())

"""Create the four device logins: store, tpt, tent and office.

    python manage.py create_device_accounts            # asks for each password
    TURKEYRUN_DEVICE_PASSWORD=... python manage.py create_device_accounts --noinput

Accounts that already exist are left alone unless --reset-passwords is given.
`office` can also open Django admin (/admin/).
"""

import getpass
import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from turkeyrun.devices import ACCOUNT_PLACES

PASSWORD_ENV = "TURKEYRUN_DEVICE_PASSWORD"
ADMIN_ACCOUNTS = {"office"}


class Command(BaseCommand):
    help = "Create the device logins (store, tpt, tent, office)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--noinput",
            action="store_true",
            help=f"Don't ask: give every new account the password in ${PASSWORD_ENV}.",
        )
        parser.add_argument(
            "--reset-passwords",
            action="store_true",
            help="Also set a new password for accounts that already exist.",
        )

    def handle(self, *args, noinput, reset_passwords, **options):
        User = get_user_model()
        shared_password = None
        if noinput:
            shared_password = os.environ.get(PASSWORD_ENV)
            if not shared_password:
                raise CommandError(f"--noinput needs the password in ${PASSWORD_ENV}.")

        with transaction.atomic():  # all accounts or none
            for username in ACCOUNT_PLACES:
                self.create_or_reset(User, username, shared_password, reset_passwords)

    def create_or_reset(self, User, username, shared_password, reset_passwords):
        user = User.objects.filter(username=username).first()
        if user and not reset_passwords:
            self.stdout.write(f"{username}: already exists, left alone")
            return
        is_new = user is None
        if is_new:
            user = User(username=username)
        user.is_staff = user.is_superuser = username in ADMIN_ACCOUNTS
        password = shared_password or self.ask_password(user)
        try:
            validate_password(password, user)
        except ValidationError as error:
            raise CommandError(f"{username}: {' '.join(error.messages)}") from error
        user.set_password(password)
        user.save()
        self.stdout.write(self.style.SUCCESS(f"{username}: {'created' if is_new else 'password reset'}"))

    def ask_password(self, user):
        while True:
            password = getpass.getpass(f"Password for {user.username}: ")
            if password != getpass.getpass(f"Password for {user.username} (again): "):
                self.stderr.write("The passwords don't match. Try again.")
                continue
            try:
                validate_password(password, user)
            except ValidationError as error:
                self.stderr.write(" ".join(error.messages))
                continue
            return password

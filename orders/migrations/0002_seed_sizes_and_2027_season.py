"""Load the 11 turkey sizes and the 2027 season.

Runs once, with `migrate`. After that the sizes and seasons are edited in
Django admin; re-running this migration never overwrites those edits.
"""

from datetime import date
from decimal import Decimal

from django.db import migrations

# 2 lb ranges from 8 to 30 lb: 8–10, 10–12, …, 28–30.
SIZES = [(low, low + 2) for low in range(8, 30, 2)]

# Thanksgiving 2027 is Thursday, Nov 25. Pickups run Sunday to Wednesday before it.
SEASON_2027 = {"year": 2027, "first_pickup_day": date(2027, 11, 21), "last_pickup_day": date(2027, 11, 24)}


def description(low, high):
    return f"Turkey {low}–{high} lb"


def seed(apps, schema_editor):
    Item = apps.get_model("orders", "Item")
    Season = apps.get_model("orders", "Season")
    for position, (low, high) in enumerate(SIZES, start=1):
        Item.objects.get_or_create(
            description=description(low, high),
            defaults={
                "category": "turkey",
                "min_weight_lb": Decimal(low),
                "max_weight_lb": Decimal(high),
                "sort_order": position,
            },
        )
    Season.objects.get_or_create(
        year=SEASON_2027["year"],
        defaults={k: v for k, v in SEASON_2027.items() if k != "year"},
    )


def unseed(apps, schema_editor):
    Item = apps.get_model("orders", "Item")
    Season = apps.get_model("orders", "Season")
    Item.objects.filter(description__in=[description(low, high) for low, high in SIZES]).delete()
    Season.objects.filter(year=SEASON_2027["year"]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("orders", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]

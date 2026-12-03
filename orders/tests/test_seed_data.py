from datetime import date, timedelta
from decimal import Decimal

from django.db import IntegrityError
from django.test import TestCase

from orders.models import Item, Season


class SeedDataTests(TestCase):
    """The data migration loads the 11 sizes and the 2027 season."""

    def test_eleven_turkey_sizes_in_two_pound_steps(self):
        sizes = list(Item.objects.all())
        self.assertEqual(len(sizes), 11)
        self.assertEqual(
            [(s.min_weight_lb, s.max_weight_lb) for s in sizes],
            [(Decimal(low), Decimal(low + 2)) for low in range(8, 30, 2)],
        )
        self.assertEqual(sizes[0].description, "Turkey 8–10 lb")
        self.assertEqual(sizes[-1].description, "Turkey 28–30 lb")
        self.assertTrue(all(s.category == Item.Category.TURKEY and s.active for s in sizes))

    def test_size_label(self):
        self.assertEqual([s.size_label for s in Item.objects.all()][:3], ["8–10", "10–12", "12–14"])
        self.assertEqual(Item(description="Pumpkin pie").size_label, "Pumpkin pie")

    def test_2027_pickup_days_are_sunday_to_wednesday_before_thanksgiving(self):
        season = Season.objects.get(year=2027)
        days = season.pickup_days()
        self.assertEqual([d.strftime("%a") for d in days], ["Sun", "Mon", "Tue", "Wed"])
        thanksgiving = days[-1] + timedelta(days=1)
        # Thanksgiving is the fourth Thursday of November.
        november_thursdays = [date(2027, 11, d) for d in range(1, 31) if date(2027, 11, d).weekday() == 3]
        self.assertEqual(thanksgiving, november_thursdays[3])
        self.assertEqual(thanksgiving, date(2027, 11, 25))


class ConstraintTests(TestCase):
    def test_item_min_weight_cannot_be_above_max(self):
        with self.assertRaises(IntegrityError):
            Item.objects.create(description="Backwards", min_weight_lb=12, max_weight_lb=10)

    def test_item_without_weights_is_allowed(self):
        Item.objects.create(description="Pumpkin pie")

    def test_season_days_must_be_in_order(self):
        with self.assertRaises(IntegrityError):
            Season.objects.create(year=2028, first_pickup_day=date(2028, 11, 22), last_pickup_day=date(2028, 11, 19))

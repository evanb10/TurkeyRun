from datetime import timedelta

from django.db import models
from django.db.models import F, Q


class Item(models.Model):
    """Something the farm sells. In the POC: the 11 turkey sizes.

    Sizes are items, not a separate turkeys table (see docs/data-model.md):
    a size change just points an order line at a different item.
    """

    class Category(models.TextChoices):
        TURKEY = "turkey", "Turkey"

    description = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.TURKEY)
    min_weight_lb = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    max_weight_lb = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    active = models.BooleanField(default=True, help_text="Untick to hide an item without deleting it.")
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["sort_order", "id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(min_weight_lb__isnull=True)
                | Q(max_weight_lb__isnull=True)
                | Q(min_weight_lb__lte=F("max_weight_lb")),
                name="item_min_weight_not_above_max",
            ),
        ]

    def __str__(self):
        return self.description

    @property
    def size_label(self):
        """'18–20' for a turkey size, or the description for anything without a weight range."""
        if self.min_weight_lb is None or self.max_weight_lb is None:
            return self.description
        return f"{self.min_weight_lb.normalize():f}–{self.max_weight_lb.normalize():f}"


class Season(models.Model):
    """One Thanksgiving. Order numbers start again at 1 in each season."""

    year = models.PositiveSmallIntegerField(primary_key=True)
    first_pickup_day = models.DateField()
    last_pickup_day = models.DateField()

    class Meta:
        ordering = ["-year"]
        constraints = [
            models.CheckConstraint(
                condition=Q(first_pickup_day__lte=F("last_pickup_day")),
                name="season_pickup_days_in_order",
            ),
        ]

    def __str__(self):
        return str(self.year)

    def pickup_days(self):
        days = (self.last_pickup_day - self.first_pickup_day).days
        return [self.first_pickup_day + timedelta(days=n) for n in range(days + 1)]

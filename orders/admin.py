from django.contrib import admin

from .models import Item, Season


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ["description", "category", "min_weight_lb", "max_weight_lb", "sort_order", "active"]
    list_editable = ["sort_order", "active"]
    list_filter = ["category", "active"]


@admin.register(Season)
class SeasonAdmin(admin.ModelAdmin):
    list_display = ["year", "first_pickup_day", "last_pickup_day"]

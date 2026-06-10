from django.contrib import admin

from .models import HabitLog, HabitType, SyncState


@admin.register(HabitType)
class HabitTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "icon", "color", "google_calendar_id", "is_active")
    list_filter = ("is_active",)


@admin.register(HabitLog)
class HabitLogAdmin(admin.ModelAdmin):
    list_display = ("habit_type", "date", "source", "note")
    list_filter = ("habit_type", "source")
    date_hierarchy = "date"


@admin.register(SyncState)
class SyncStateAdmin(admin.ModelAdmin):
    list_display = ("habit_type", "last_sync")

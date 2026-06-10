from rest_framework import serializers

from .models import HabitLog, HabitType


class HabitTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = HabitType
        fields = [
            "id",
            "name",
            "color",
            "icon",
            "google_calendar_id",
            "created_at",
            "is_active",
        ]
        read_only_fields = ["id", "created_at", "is_active"]


class HabitLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = HabitLog
        fields = [
            "id",
            "habit_type",
            "date",
            "note",
            "source",
            "google_event_id",
            "created_at",
        ]
        # Manual API writes can never claim to be calendar-sourced.
        read_only_fields = ["id", "source", "google_event_id", "created_at"]

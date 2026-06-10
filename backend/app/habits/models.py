from django.db import models


class HabitType(models.Model):
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7)
    icon = models.CharField(max_length=10)
    google_calendar_id = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return self.name


class HabitLog(models.Model):
    class Source(models.TextChoices):
        MANUAL = "manual", "Manual"
        GOOGLE_CALENDAR = "google_calendar", "Google Calendar"

    habit_type = models.ForeignKey(
        HabitType, on_delete=models.CASCADE, related_name="logs"
    )
    date = models.DateField()
    note = models.CharField(max_length=500, blank=True, default="")
    source = models.CharField(
        max_length=20, choices=Source.choices, default=Source.MANUAL
    )
    google_event_id = models.CharField(
        max_length=255, null=True, blank=True, unique=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.habit_type.name} @ {self.date}"


class SyncState(models.Model):
    habit_type = models.OneToOneField(
        HabitType, on_delete=models.CASCADE, related_name="sync_state"
    )
    sync_token = models.CharField(max_length=512, null=True, blank=True)
    last_sync = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"SyncState({self.habit_type.name})"

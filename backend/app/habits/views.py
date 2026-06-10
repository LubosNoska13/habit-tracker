from collections import defaultdict
from datetime import datetime

from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from .models import HabitLog, HabitType
from .serializers import HabitLogSerializer, HabitTypeSerializer
from .stats import current_streak, longest_streak


class HabitTypeViewSet(viewsets.ModelViewSet):
    serializer_class = HabitTypeSerializer
    queryset = HabitType.objects.filter(is_active=True)

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=["is_active"])


class HabitLogViewSet(viewsets.ModelViewSet):
    serializer_class = HabitLogSerializer
    http_method_names = ["get", "post", "delete", "head", "options"]

    def get_queryset(self):
        qs = HabitLog.objects.all()
        habit = self.request.query_params.get("habit")
        if habit:
            qs = qs.filter(habit_type_id=habit)
        month = self.request.query_params.get("month")
        if month:
            try:
                parsed = datetime.strptime(month, "%Y-%m")
            except ValueError:
                pass
            else:
                qs = qs.filter(date__year=parsed.year, date__month=parsed.month)
        return qs

    def perform_destroy(self, instance):
        if instance.source != HabitLog.Source.MANUAL:
            raise PermissionDenied("Google Calendar logs cannot be deleted manually.")
        instance.delete()


@api_view(["GET"])
def stats_summary(request):
    today = timezone.localdate()
    habits = HabitType.objects.filter(is_active=True)

    dates_by_habit = defaultdict(set)
    counts = defaultdict(int)
    rows = HabitLog.objects.filter(habit_type__in=habits).values_list(
        "habit_type_id", "date"
    )
    for habit_id, log_date in rows:
        dates_by_habit[habit_id].add(log_date)
        counts[habit_id] += 1

    summary = []
    for habit in habits:
        dates = dates_by_habit[habit.id]
        summary.append(
            {
                "habit_id": habit.id,
                "habit_name": habit.name,
                "color": habit.color,
                "current_streak": current_streak(dates, today),
                "longest_streak": longest_streak(dates),
                "month_count": sum(
                    1
                    for d in dates
                    if d.year == today.year and d.month == today.month
                ),
                "total_count": counts[habit.id],
                "today_done": today in dates,
            }
        )
    return Response(summary)

from datetime import datetime

from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied

from .models import HabitLog, HabitType
from .serializers import HabitLogSerializer, HabitTypeSerializer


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

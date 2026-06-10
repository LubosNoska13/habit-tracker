from rest_framework import status
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.response import Response

from app.habits.models import HabitLog, HabitType, SyncState

from .utils import HasSyncToken, parse_event_date


def _upsert(event):
    """Map one calendar event to a HabitLog. Returns 'created' | 'updated' | 'skipped'."""
    habit = HabitType.objects.filter(
        google_calendar_id=event.get("calendar_id")
    ).first()
    event_date = parse_event_date(event.get("start"))
    if habit is None or event_date is None or not event.get("id"):
        return "skipped"
    _, created = HabitLog.objects.update_or_create(
        google_event_id=event["id"],
        defaults={
            "habit_type": habit,
            "date": event_date,
            "note": event.get("summary") or "",
            "source": HabitLog.Source.GOOGLE_CALENDAR,
        },
    )
    SyncState.objects.update_or_create(habit_type=habit)
    return "created" if created else "updated"


@api_view(["POST"])
@authentication_classes([])
@permission_classes([HasSyncToken])
def bulk_sync(request):
    events = request.data if isinstance(request.data, list) else []
    counts = {"created": 0, "updated": 0, "skipped": 0}
    for event in events:
        counts[_upsert(event)] += 1
    return Response(counts)


@api_view(["POST"])
@authentication_classes([])
@permission_classes([HasSyncToken])
def event_sync(request):
    event = request.data
    if not isinstance(event, dict) or not event.get("id"):
        return Response({"detail": "Invalid event."}, status=status.HTTP_400_BAD_REQUEST)

    if event.get("status") == "cancelled":
        deleted, _ = HabitLog.objects.filter(google_event_id=event["id"]).delete()
        return Response({"status": "deleted" if deleted else "skipped"})

    return Response({"status": _upsert(event)})

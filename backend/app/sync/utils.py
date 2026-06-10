from datetime import date, datetime

from django.conf import settings
from django.utils.crypto import constant_time_compare
from rest_framework.permissions import BasePermission


def parse_event_date(start) -> date | None:
    """Accept Google-style start values and return the event's date.

    Handles "YYYY-MM-DD", ISO datetime strings, and {"date": ...} /
    {"dateTime": ...} objects as sent by the Calendar API / n8n.
    """
    if isinstance(start, dict):
        start = start.get("date") or start.get("dateTime")
    if not isinstance(start, str):
        return None
    try:
        return datetime.fromisoformat(start.replace("Z", "+00:00")).date()
    except ValueError:
        return None


class HasSyncToken(BasePermission):
    """Authorize n8n requests via the X-Sync-Token header."""

    def has_permission(self, request, view):
        token = request.headers.get("X-Sync-Token", "")
        return bool(settings.SYNC_API_KEY) and constant_time_compare(
            token, settings.SYNC_API_KEY
        )

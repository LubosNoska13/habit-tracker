from datetime import date

from django.test import SimpleTestCase, override_settings
from rest_framework.test import APITestCase

from app.habits.models import HabitLog, HabitType, SyncState
from app.sync.utils import parse_event_date

TOKEN = "test-sync-token"
HEADERS = {"X-Sync-Token": TOKEN}


class ParseEventDateTests(SimpleTestCase):
    def test_plain_date_string(self):
        self.assertEqual(parse_event_date("2026-06-09"), date(2026, 6, 9))

    def test_iso_datetime_string(self):
        self.assertEqual(
            parse_event_date("2026-06-09T07:30:00+02:00"), date(2026, 6, 9)
        )

    def test_google_date_object(self):
        self.assertEqual(parse_event_date({"date": "2026-06-09"}), date(2026, 6, 9))

    def test_google_datetime_object(self):
        self.assertEqual(
            parse_event_date({"dateTime": "2026-06-09T07:30:00Z"}), date(2026, 6, 9)
        )

    def test_invalid(self):
        self.assertIsNone(parse_event_date("nonsense"))
        self.assertIsNone(parse_event_date(None))
        self.assertIsNone(parse_event_date({}))


@override_settings(SYNC_API_KEY=TOKEN)
class SyncAuthTests(APITestCase):
    def test_missing_token_rejected(self):
        res = self.client.post("/api/sync/bulk/", [], format="json")
        self.assertEqual(res.status_code, 403)

    def test_wrong_token_rejected(self):
        res = self.client.post(
            "/api/sync/bulk/", [], format="json", headers={"X-Sync-Token": "nope"}
        )
        self.assertEqual(res.status_code, 403)

    @override_settings(SYNC_API_KEY="")
    def test_unconfigured_key_rejected(self):
        res = self.client.post(
            "/api/sync/bulk/", [], format="json", headers={"X-Sync-Token": ""}
        )
        self.assertEqual(res.status_code, 403)


@override_settings(SYNC_API_KEY=TOKEN)
class BulkSyncTests(APITestCase):
    def setUp(self):
        self.habit = HabitType.objects.create(
            name="Run", color="#22c55e", icon="🏃", google_calendar_id="cal-run"
        )

    def post(self, payload):
        return self.client.post(
            "/api/sync/bulk/", payload, format="json", headers=HEADERS
        )

    def test_creates_logs_idempotently(self):
        payload = [
            {"id": "e1", "summary": "Morning run", "start": "2026-06-08", "calendar_id": "cal-run"},
            {"id": "e2", "summary": "Run", "start": {"dateTime": "2026-06-09T07:00:00Z"}, "calendar_id": "cal-run"},
        ]
        res = self.post(payload)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json(), {"created": 2, "updated": 0, "skipped": 0})

        res = self.post(payload)
        self.assertEqual(res.json(), {"created": 0, "updated": 2, "skipped": 0})
        self.assertEqual(HabitLog.objects.count(), 2)

        log = HabitLog.objects.get(google_event_id="e1")
        self.assertEqual(log.source, "google_calendar")
        self.assertEqual(log.note, "Morning run")
        self.assertEqual(log.date, date(2026, 6, 8))

    def test_unknown_calendar_and_bad_date_skipped(self):
        payload = [
            {"id": "e1", "summary": "x", "start": "2026-06-08", "calendar_id": "cal-unknown"},
            {"id": "e2", "summary": "x", "start": "garbage", "calendar_id": "cal-run"},
        ]
        res = self.post(payload)
        self.assertEqual(res.json(), {"created": 0, "updated": 0, "skipped": 2})
        self.assertEqual(HabitLog.objects.count(), 0)

    def test_updates_sync_state(self):
        self.post([{"id": "e1", "summary": "x", "start": "2026-06-08", "calendar_id": "cal-run"}])
        self.assertTrue(SyncState.objects.filter(habit_type=self.habit).exists())


@override_settings(SYNC_API_KEY=TOKEN)
class EventSyncTests(APITestCase):
    def setUp(self):
        self.habit = HabitType.objects.create(
            name="Run", color="#22c55e", icon="🏃", google_calendar_id="cal-run"
        )

    def post(self, payload):
        return self.client.post(
            "/api/sync/event/", payload, format="json", headers=HEADERS
        )

    def test_upsert(self):
        ev = {"id": "e1", "summary": "Run", "start": "2026-06-09", "calendar_id": "cal-run", "status": "confirmed"}
        res = self.post(ev)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "created")

        ev["summary"] = "Long run"
        res = self.post(ev)
        self.assertEqual(res.json()["status"], "updated")
        self.assertEqual(HabitLog.objects.get(google_event_id="e1").note, "Long run")

    def test_cancelled_deletes_log(self):
        HabitLog.objects.create(
            habit_type=self.habit,
            date=date(2026, 6, 9),
            source="google_calendar",
            google_event_id="e1",
        )
        res = self.post({"id": "e1", "status": "cancelled"})
        self.assertEqual(res.json()["status"], "deleted")
        self.assertEqual(HabitLog.objects.count(), 0)

    def test_unknown_calendar_skipped(self):
        res = self.post(
            {"id": "e1", "summary": "x", "start": "2026-06-09", "calendar_id": "cal-x", "status": "confirmed"}
        )
        self.assertEqual(res.json()["status"], "skipped")

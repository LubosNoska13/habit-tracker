from datetime import date

from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from app.habits.models import HabitLog, HabitType


class AuthenticatedAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("owner", "owner@example.com", "pw")
        self.client.force_authenticate(self.user)


class HabitEndpointTests(AuthenticatedAPITestCase):
    def test_requires_authentication(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/habits/").status_code, 403)

    def test_list_only_active(self):
        HabitType.objects.create(name="Run", color="#22c55e", icon="🏃")
        HabitType.objects.create(
            name="Old", color="#666666", icon="🗑️", is_active=False
        )
        res = self.client.get("/api/habits/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual([h["name"] for h in res.json()], ["Run"])

    def test_create(self):
        res = self.client.post(
            "/api/habits/",
            {"name": "Read", "color": "#3b82f6", "icon": "📖"},
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.json()["name"], "Read")
        self.assertTrue(res.json()["is_active"])

    def test_partial_update(self):
        habit = HabitType.objects.create(name="Run", color="#22c55e", icon="🏃")
        res = self.client.patch(
            f"/api/habits/{habit.id}/", {"name": "Jog"}, format="json"
        )
        self.assertEqual(res.status_code, 200)
        habit.refresh_from_db()
        self.assertEqual(habit.name, "Jog")

    def test_delete_is_soft(self):
        habit = HabitType.objects.create(name="Run", color="#22c55e", icon="🏃")
        res = self.client.delete(f"/api/habits/{habit.id}/")
        self.assertEqual(res.status_code, 204)
        habit.refresh_from_db()
        self.assertFalse(habit.is_active)


class LogEndpointTests(AuthenticatedAPITestCase):
    def setUp(self):
        super().setUp()
        self.run = HabitType.objects.create(name="Run", color="#22c55e", icon="🏃")
        self.read = HabitType.objects.create(name="Read", color="#3b82f6", icon="📖")

    def test_filter_by_habit_and_month(self):
        HabitLog.objects.create(habit_type=self.run, date=date(2026, 6, 1))
        HabitLog.objects.create(habit_type=self.run, date=date(2026, 5, 31))
        HabitLog.objects.create(habit_type=self.read, date=date(2026, 6, 2))
        res = self.client.get(f"/api/logs/?habit={self.run.id}&month=2026-06")
        self.assertEqual(res.status_code, 200)
        dates = [l["date"] for l in res.json()]
        self.assertEqual(dates, ["2026-06-01"])

    def test_invalid_month_ignored(self):
        HabitLog.objects.create(habit_type=self.run, date=date(2026, 6, 1))
        res = self.client.get(f"/api/logs/?habit={self.run.id}&month=garbage")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.json()), 1)

    def test_create_manual_log(self):
        res = self.client.post(
            "/api/logs/",
            {"habit_type": self.run.id, "date": "2026-06-09", "note": "5k"},
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        body = res.json()
        self.assertEqual(body["source"], "manual")
        self.assertEqual(body["note"], "5k")

    def test_delete_manual_log(self):
        log = HabitLog.objects.create(habit_type=self.run, date=date(2026, 6, 1))
        res = self.client.delete(f"/api/logs/{log.id}/")
        self.assertEqual(res.status_code, 204)
        self.assertFalse(HabitLog.objects.filter(id=log.id).exists())

    def test_cannot_delete_google_calendar_log(self):
        log = HabitLog.objects.create(
            habit_type=self.run,
            date=date(2026, 6, 1),
            source="google_calendar",
            google_event_id="evt-1",
        )
        res = self.client.delete(f"/api/logs/{log.id}/")
        self.assertEqual(res.status_code, 403)
        self.assertTrue(HabitLog.objects.filter(id=log.id).exists())

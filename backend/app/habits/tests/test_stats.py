from datetime import date, timedelta

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APITestCase
from django.test import SimpleTestCase

from app.habits.models import HabitLog, HabitType
from app.habits.stats import current_streak, longest_streak

TODAY = date(2026, 6, 10)


def days_ago(n):
    return TODAY - timedelta(days=n)


class CurrentStreakTests(SimpleTestCase):
    def test_empty(self):
        self.assertEqual(current_streak(set(), TODAY), 0)

    def test_includes_today(self):
        dates = {days_ago(0), days_ago(1), days_ago(2)}
        self.assertEqual(current_streak(dates, TODAY), 3)

    def test_grace_day_when_today_not_logged(self):
        dates = {days_ago(1), days_ago(2)}
        self.assertEqual(current_streak(dates, TODAY), 2)

    def test_broken_streak(self):
        dates = {days_ago(2), days_ago(3)}
        self.assertEqual(current_streak(dates, TODAY), 0)

    def test_gap_stops_count(self):
        dates = {days_ago(0), days_ago(1), days_ago(3), days_ago(4)}
        self.assertEqual(current_streak(dates, TODAY), 2)


class LongestStreakTests(SimpleTestCase):
    def test_empty(self):
        self.assertEqual(longest_streak(set()), 0)

    def test_single_day(self):
        self.assertEqual(longest_streak({TODAY}), 1)

    def test_across_gaps(self):
        dates = {
            date(2026, 1, 1),
            date(2026, 1, 2),
            date(2026, 1, 3),
            date(2026, 1, 4),
            date(2026, 2, 1),
            date(2026, 2, 2),
        }
        self.assertEqual(longest_streak(dates), 4)


class StatsSummaryEndpointTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("owner", "owner@example.com", "pw")
        self.client.force_authenticate(self.user)
        self.habit = HabitType.objects.create(name="Run", color="#22c55e", icon="🏃")

    def test_requires_authentication(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/stats/summary/").status_code, 403)

    def test_summary_shape_and_values(self):
        today = timezone.localdate()
        for n in (0, 1, 2):
            HabitLog.objects.create(habit_type=self.habit, date=today - timedelta(days=n))
        HabitLog.objects.create(
            habit_type=self.habit, date=today - timedelta(days=400)
        )
        inactive = HabitType.objects.create(
            name="Old", color="#666666", icon="🗑️", is_active=False
        )
        HabitLog.objects.create(habit_type=inactive, date=today)

        res = self.client.get("/api/stats/summary/")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(len(body), 1)
        entry = body[0]
        self.assertEqual(entry["habit_id"], self.habit.id)
        self.assertEqual(entry["habit_name"], "Run")
        self.assertEqual(entry["color"], "#22c55e")
        self.assertEqual(entry["current_streak"], 3)
        self.assertEqual(entry["longest_streak"], 3)
        self.assertEqual(entry["total_count"], 4)
        self.assertTrue(entry["today_done"])
        # logs 0..2 days ago that fall in the current month
        expected_month = sum(
            1
            for n in (0, 1, 2)
            if (today - timedelta(days=n)).month == today.month
            and (today - timedelta(days=n)).year == today.year
        )
        self.assertEqual(entry["month_count"], expected_month)

    def test_habit_without_logs(self):
        res = self.client.get("/api/stats/summary/")
        entry = res.json()[0]
        self.assertEqual(entry["current_streak"], 0)
        self.assertEqual(entry["longest_streak"], 0)
        self.assertEqual(entry["month_count"], 0)
        self.assertEqual(entry["total_count"], 0)
        self.assertFalse(entry["today_done"])

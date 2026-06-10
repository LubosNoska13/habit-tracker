from datetime import date

from django.db import IntegrityError
from django.test import TestCase

from app.habits.models import HabitLog, HabitType, SyncState


class HabitTypeTests(TestCase):
    def test_defaults_and_str(self):
        habit = HabitType.objects.create(name="Run", color="#22c55e", icon="🏃")
        self.assertTrue(habit.is_active)
        self.assertIsNone(habit.google_calendar_id)
        self.assertIsNotNone(habit.created_at)
        self.assertEqual(str(habit), "Run")


class HabitLogTests(TestCase):
    def setUp(self):
        self.habit = HabitType.objects.create(name="Run", color="#22c55e", icon="🏃")

    def test_defaults(self):
        log = HabitLog.objects.create(habit_type=self.habit, date=date(2026, 6, 1))
        self.assertEqual(log.source, "manual")
        self.assertEqual(log.note, "")
        self.assertIsNone(log.google_event_id)

    def test_google_event_id_unique(self):
        HabitLog.objects.create(
            habit_type=self.habit,
            date=date(2026, 6, 1),
            source="google_calendar",
            google_event_id="evt-1",
        )
        with self.assertRaises(IntegrityError):
            HabitLog.objects.create(
                habit_type=self.habit,
                date=date(2026, 6, 2),
                source="google_calendar",
                google_event_id="evt-1",
            )

    def test_multiple_manual_logs_without_event_id(self):
        HabitLog.objects.create(habit_type=self.habit, date=date(2026, 6, 1))
        HabitLog.objects.create(habit_type=self.habit, date=date(2026, 6, 2))
        self.assertEqual(self.habit.logs.count(), 2)


class SyncStateTests(TestCase):
    def test_one_to_one(self):
        habit = HabitType.objects.create(name="Read", color="#3b82f6", icon="📖")
        state = SyncState.objects.create(habit_type=habit, sync_token="tok")
        self.assertEqual(habit.sync_state, state)
        self.assertIsNotNone(state.last_sync)
        with self.assertRaises(IntegrityError):
            SyncState.objects.create(habit_type=habit)

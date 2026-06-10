from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import HabitLogViewSet, HabitTypeViewSet, stats_summary

router = DefaultRouter()
router.register("habits", HabitTypeViewSet, basename="habits")
router.register("logs", HabitLogViewSet, basename="logs")

urlpatterns = [
    path("stats/summary/", stats_summary),
    *router.urls,
]

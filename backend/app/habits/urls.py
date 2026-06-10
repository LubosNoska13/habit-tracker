from django.urls import path
from rest_framework.routers import DefaultRouter

from .auth_views import current_user, logout_view
from .views import HabitLogViewSet, HabitTypeViewSet, stats_summary

router = DefaultRouter()
router.register("habits", HabitTypeViewSet, basename="habits")
router.register("logs", HabitLogViewSet, basename="logs")

urlpatterns = [
    path("auth/user/", current_user),
    path("auth/logout/", logout_view),
    path("stats/summary/", stats_summary),
    *router.urls,
]

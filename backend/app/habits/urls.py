from rest_framework.routers import DefaultRouter

from .views import HabitLogViewSet, HabitTypeViewSet

router = DefaultRouter()
router.register("habits", HabitTypeViewSet, basename="habits")
router.register("logs", HabitLogViewSet, basename="logs")

urlpatterns = router.urls

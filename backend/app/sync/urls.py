from django.urls import path

from .views import bulk_sync, event_sync

urlpatterns = [
    path("bulk/", bulk_sync),
    path("event/", event_sync),
]

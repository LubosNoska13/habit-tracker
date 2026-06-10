from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("api/", include("app.habits.urls")),
    path("api/sync/", include("app.sync.urls")),
]

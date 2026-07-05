from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("apps.users.urls")),
    path("api/bands/", include("apps.bands.urls")),
    path("api/conversations/", include("apps.messaging.urls")),
    path("api/wilayah/", include("apps.wilayah.urls")),
    path("api/popups/", include("apps.popups.urls")),
    path("api/testers/", include("apps.testers.urls")),
]

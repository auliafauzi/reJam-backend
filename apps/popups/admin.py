from django.contrib import admin
from django.utils import timezone

from .models import Popup, PopupImpression


@admin.register(Popup)
class PopupAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "popup_type",
        "is_active",
        "priority",
        "frequency",
        "active_from",
        "active_until",
        "impression_count",
    )
    list_filter = ("popup_type", "is_active", "frequency")
    search_fields = ("title", "body")
    ordering = ("-priority", "-created_at")

    fieldsets = (
        (None, {
            "fields": ("title", "body", "image_url", "popup_type")
        }),
        ("Call to action", {
            "fields": ("cta_text", "cta_action"),
        }),
        ("Visibility", {
            "fields": ("is_active", "priority", "active_from", "active_until", "frequency"),
        }),
        ("Targeting (JSON — supports nested \"all\"/\"any\")", {
            "fields": ("condition_rules",),
            "description": (
                "Leave as {} to show to everyone. Example: "
                '{"all": [{"field": "onboarding_complete", "op": "eq", "value": true}, '
                '{"field": "jam_session_count", "op": "eq", "value": 0}]}. '
                "Allowed fields: onboarding_complete, kota, kecamatan, genre_utama, "
                "alatmusik_utama, is_staff, is_superuser, jam_session_count, days_since_signup. "
                "Allowed ops: eq, neq, gt, gte, lt, lte, in, contains."
            ),
        }),
    )

    def impression_count(self, obj):
        return obj.impressions.count()
    impression_count.short_description = "Impressions"


@admin.register(PopupImpression)
class PopupImpressionAdmin(admin.ModelAdmin):
    list_display = ("popup", "user", "shown_at", "dismissed_at", "clicked_cta")
    list_filter = ("popup", "clicked_cta")
    search_fields = ("user__username", "user__email", "popup__title")
    date_hierarchy = "shown_at"
    readonly_fields = ("user", "popup", "shown_at", "dismissed_at", "clicked_cta")

    def has_add_permission(self, request):
        # Impressions are only ever created by the API, not manually.
        return False

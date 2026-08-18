from django.conf import settings
from django.db import models


class Popup(models.Model):
    class PopupType(models.TextChoices):
        INFO = "info", "Info"
        AD = "ad", "Ad"
        ANNOUNCEMENT = "announcement", "Announcement"

    class Frequency(models.TextChoices):
        ONCE_EVER = "once_ever", "Once ever"
        ONCE_PER_DAY = "once_per_day", "Once per day"
        EVERY_LOGIN = "every_login", "Every login"
        UNTIL_DISMISSED = "until_dismissed", "Until dismissed"

    title = models.CharField(max_length=200)
    body = models.TextField()
    image_url = models.URLField(blank=True)
    cta_text = models.CharField(max_length=50, blank=True)
    cta_action = models.CharField(
        max_length=200,
        blank=True,
        help_text="Deep link or route the app should navigate to, e.g. /jam-sessions",
    )

    popup_type = models.CharField(
        max_length=20, choices=PopupType.choices, default=PopupType.INFO
    )
    priority = models.PositiveIntegerField(
        default=0, help_text="Higher shows first if multiple popups qualify at once"
    )

    active_from = models.DateTimeField(null=True, blank=True)
    active_until = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    frequency = models.CharField(
        max_length=20, choices=Frequency.choices, default=Frequency.ONCE_EVER
    )

    # Structured, nested targeting rules. Evaluated by rule_engine.py against
    # a fixed whitelist of user fields — never executed as code. Example:
    # {
    #   "all": [
    #     {"field": "onboarding_complete", "op": "eq", "value": true},
    #     {"any": [
    #       {"field": "jam_session_count", "op": "eq", "value": 0},
    #       {"field": "days_since_signup", "op": "lt", "value": 3}
    #     ]}
    #   ]
    # }
    # An empty dict/null means "no targeting — show to everyone".
    condition_rules = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-priority", "-created_at"]

    def __str__(self):
        return self.title


class PopupImpression(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="popup_impressions"
    )
    popup = models.ForeignKey(
        Popup, on_delete=models.CASCADE, related_name="impressions"
    )
    shown_at = models.DateTimeField(auto_now_add=True)
    dismissed_at = models.DateTimeField(null=True, blank=True)
    clicked_cta = models.BooleanField(default=False)

    class Meta:
        ordering = ["-shown_at"]
        indexes = [
            models.Index(fields=["user", "popup", "shown_at"]),
        ]

    def __str__(self):
        return f"{self.popup.title} → {self.user}"

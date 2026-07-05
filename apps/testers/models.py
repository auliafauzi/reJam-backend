from django.db import models


class TesterSignup(models.Model):
    class Platform(models.TextChoices):
        ANDROID = "android", "Android"
        IOS = "ios", "iOS"

    name = models.CharField(max_length=100)
    whatsapp = models.CharField(max_length=20)
    platform = models.CharField(max_length=10, choices=Platform.choices)
    # Only meaningful when platform == android — the Google account email
    # that needs to be added to the Play Console tester list.
    email = models.EmailField(blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "tester_signups"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.platform})"

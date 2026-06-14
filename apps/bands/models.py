import uuid
from django.db import models
from django.conf import settings
from django.contrib.postgres.fields import ArrayField


class Band(models.Model):
    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"
        PROFESSIONAL = "professional", "Professional"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nama = models.CharField(max_length=100)
    genre = models.CharField(max_length=100)
    kota = models.CharField(max_length=100, blank=True, default="")
    kecamatan = models.CharField(max_length=100, blank=True, default="")
    level = models.CharField(max_length=15, choices=Level.choices, blank=True, default="")

    # Band roles — FK to User, nullable (slot not yet filled)
    vokalis = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="band_vokalis"
    )
    gitaris = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="band_gitaris"
    )
    bassist = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="band_bassist"
    )
    drummer = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="band_drummer"
    )

    # Rehearsal
    rehersal_place = models.CharField(max_length=200, blank=True, default="")
    rehersal_datetime = models.DateTimeField(null=True, blank=True)

    # Songlist stored as array of strings "Artist - Title"
    songlist = ArrayField(models.CharField(max_length=200), default=list, blank=True)

    # Admin — the user who manages this band
    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="admin_bands"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "bands"
        ordering = ["created_at"]

    def __str__(self):
        return self.nama


class Conversation(models.Model):
    """
    A 1-on-1 conversation between a band (represented by its admin)
    and a specific user. Each (band, user) pair has exactly one conversation.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    band = models.ForeignKey(Band, on_delete=models.CASCADE, related_name="conversations")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="conversations"
    )
    # Has the invited user replied at least once?
    has_replied = models.BooleanField(default=False)
    # Role the band is inviting this user for
    invited_role = models.CharField(max_length=20, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "conversations"
        unique_together = [("band", "user")]

    def __str__(self):
        return f"{self.band.nama} ↔ {self.user}"

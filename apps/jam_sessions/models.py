import uuid
from django.db import models
from django.conf import settings
from django.contrib.postgres.fields import ArrayField


class JamSession(models.Model):
    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        EARLY_INTERMEDIATE = "early_intermediate", "Early Intermediate"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nama = models.CharField(max_length=100)
    genre = ArrayField(models.CharField(max_length=50), default=list, blank=True)
    kota = models.CharField(max_length=100, blank=True, default="")
    kecamatan = models.CharField(max_length=100, blank=True, default="")
    level = models.CharField(max_length=30, choices=Level.choices, blank=True, default="")

    # JamSession roles — FK to User, nullable (slot not yet filled)
    vokalis = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="jam_session_vokalis"
    )
    gitaris = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="jam_session_gitaris"
    )
    bassist = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="jam_session_bassist"
    )
    drummer = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="jam_session_drummer"
    )

    # Rehearsal
    rehersal_place = models.CharField(max_length=200, blank=True, default="")
    rehersal_datetime = models.DateTimeField(null=True, blank=True)
    rehearsal_preference = ArrayField(models.CharField(max_length=50),default=list,blank=True)

    # Songlist stored as array of strings "Artist - Title"
    songlist = ArrayField(models.CharField(max_length=200), default=list, blank=True)

    # Admin — the user who manages this jam session
    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="admin_jam_sessions"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='created_jam_sessions',
        null=True, 
        blank=True
    )
    delete_request = models.BooleanField(default=False)

    class Meta:
        db_table = "jam_sessions"
        ordering = ["created_at"]

    def __str__(self):
        return self.nama


class Conversation(models.Model):
    """
    A 1-on-1 conversation between a jam session (represented by its admin)
    and a specific user. Each (jam_session, user) pair has exactly one conversation.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        DECLINED = "declined", "Declined"
        NEGOTIATING = "negotiating", "Negotiating"
        WAITING_PAYMENT = "waiting_payment", "Waiting for Payment"
        READY = "ready", "Ready to Jam"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    jam_session = models.ForeignKey(JamSession, on_delete=models.CASCADE, related_name="conversations")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="conversations"
    )
    # Has the invited user replied at least once?
    has_replied = models.BooleanField(default=False)
    # Role the jam session is inviting this user for
    invited_role = models.CharField(max_length=20, blank=True, default="")
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default="pending",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "conversations"
        unique_together = [("jam_session", "user")]

    def __str__(self):
        return f"{self.jam_session.nama} ↔ {self.user}"

class MessageTemplate(models.Model):
    SCENARIO_CHOICES = [
        ('invitation', 'Invitation'),
    ]

    scenario = models.CharField(max_length=50, choices=SCENARIO_CHOICES, default='invitation')
    order = models.PositiveIntegerField(default=0)
    content = models.TextField(help_text="Available placeholders: {nama_panggung}, {nama_jam_session}, {role}, {kota}")

    class Meta:
        db_table = "message_templates"
        ordering = ["scenario", "order"]

    def __str__(self):
        return f"[{self.scenario}] #{self.order}: {self.content[:50]}"

class Genre(models.Model):
    name = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "genres"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Instrument(models.Model):
    name = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "instruments"
        ordering = ["name"]

    def __str__(self):
        return self.name
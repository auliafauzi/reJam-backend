import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.contrib.postgres.fields import ArrayField


class User(AbstractUser):
    class Gender(models.TextChoices):
        MALE = "M", "Male"
        FEMALE = "F", "Female"
        OTHER = "O", "Other"

    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        EARLY_INTERMEDIATE = "early_intermediate", "Early Intermediate"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    class Subscription(models.TextChoices):
        FREE = "free", "Free"
        PRO = "pro", "Pro"
        PREMIUM = "premium", "Premium"

    class PerformanceExperience(models.TextChoices):
        PUBLIC = "public", "Pernah tampil di tempat publik"
        COMMUNITY = "community", "Pernah tampil di acara komunitas"
        NEVER = "never", "Belum pernah tampil"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    avatar_color = models.CharField(max_length=7, default="#e74c3c")

    # Profile
    nama = models.CharField(max_length=150, blank=True, default="")
    phone = models.CharField(max_length=20, blank=True, default="")
    gender = models.CharField(max_length=1, choices=Gender.choices, blank=True, default="")
    nama_panggung = models.CharField(max_length=100, blank=True, default="")

    # Music
    alatmusik = ArrayField(models.CharField(max_length=50), default=list, blank=True)
    alatmusik_utama = models.CharField(max_length=50, blank=True, default="")
    genre = ArrayField(models.CharField(max_length=50), default=list, blank=True)
    genre_utama = models.CharField(max_length=50, blank=True, default="")
    level = models.CharField(max_length=20, choices=Level.choices, blank=True, default="")
    performance_experience = models.CharField(
        max_length=20,
        choices=PerformanceExperience.choices,
        blank=True,
        default="",
    )

    # Primary location
    alamat = models.TextField(blank=True, default="")
    kota = models.CharField(max_length=100, blank=True, default="")
    kecamatan = models.CharField(max_length=100, blank=True, default="")

    # Secondary location
    alamat2 = models.TextField(blank=True, default="")
    kota2 = models.CharField(max_length=100, blank=True, default="")
    kecamatan2 = models.CharField(max_length=100, blank=True, default="")

    # Rehearsal time preferences
    rehearsal_preference = ArrayField(
        models.CharField(max_length=50),
        default=list,
        blank=True
        )

    # Onboarding completion flag
    onboarding_complete = models.BooleanField(default=False)

    # Subscription
    subscription = models.CharField(max_length=10, choices=Subscription.choices, default=Subscription.FREE)
    payment = models.CharField(max_length=100, blank=True, default="")
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    # Privacy policy & Terms/conditions
    is_terms_agreed = models.BooleanField(default=False)
    agreed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "users"

    def __str__(self):
        return self.nama_panggung or self.username

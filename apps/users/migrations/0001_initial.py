# Generated migration — adds onboarding fields to User model
from django.db import migrations, models
import django.contrib.postgres.fields
import uuid


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.CreateModel(
            name="User",
            fields=[
                ("password", models.CharField(max_length=128, verbose_name="password")),
                ("last_login", models.DateTimeField(blank=True, null=True, verbose_name="last login")),
                ("is_superuser", models.BooleanField(default=False)),
                ("username", models.CharField(max_length=150, unique=True)),
                ("first_name", models.CharField(blank=True, max_length=150)),
                ("last_name", models.CharField(blank=True, max_length=150)),
                ("email", models.EmailField(blank=True, max_length=254)),
                ("is_staff", models.BooleanField(default=False)),
                ("is_active", models.BooleanField(default=True)),
                ("date_joined", models.DateTimeField(auto_now_add=True)),
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("avatar_color", models.CharField(default="#e74c3c", max_length=7)),
                ("nama", models.CharField(blank=True, default="", max_length=150)),
                ("phone", models.CharField(blank=True, default="", max_length=20)),
                ("gender", models.CharField(blank=True, choices=[("M", "Male"), ("F", "Female"), ("O", "Other")], default="", max_length=1)),
                ("nama_panggung", models.CharField(blank=True, default="", max_length=100)),
                ("alatmusik", django.contrib.postgres.fields.ArrayField(base_field=models.CharField(max_length=50), blank=True, default=list, size=None)),
                ("alatmusik_utama", models.CharField(blank=True, default="", max_length=50)),
                ("genre", django.contrib.postgres.fields.ArrayField(base_field=models.CharField(max_length=50), blank=True, default=list, size=None)),
                ("genre_utama", models.CharField(blank=True, default="", max_length=50)),
                ("level", models.CharField(blank=True, choices=[("beginner", "Beginner"), ("intermediate", "Intermediate"), ("advanced", "Advanced"), ("professional", "Professional")], default="", max_length=15)),
                ("performance_experience", models.CharField(blank=True, choices=[("public", "Pernah tampil di tempat publik"), ("community", "Pernah tampil di acara komunitas"), ("never", "Belum pernah tampil")], default="", max_length=20)),
                ("alamat", models.TextField(blank=True, default="")),
                ("kota", models.CharField(blank=True, default="", max_length=100)),
                ("kecamatan", models.CharField(blank=True, default="", max_length=100)),
                ("direct_access", models.BooleanField(default=True)),
                ("alamat2", models.TextField(blank=True, default="")),
                ("kota2", models.CharField(blank=True, default="", max_length=100)),
                ("kecamatan2", models.CharField(blank=True, default="", max_length=100)),
                ("direct_access2", models.BooleanField(default=True)),
                ("onboarding_complete", models.BooleanField(default=False)),
                ("subscription", models.CharField(choices=[("free", "Free"), ("pro", "Pro"), ("premium", "Premium")], default="free", max_length=10)),
                ("payment", models.CharField(blank=True, default="", max_length=100)),
                ("discount", models.DecimalField(decimal_places=2, default=0, max_digits=5)),
                ("groups", models.ManyToManyField(blank=True, related_name="user_set", related_query_name="user", to="auth.group")),
                ("user_permissions", models.ManyToManyField(blank=True, related_name="user_set", related_query_name="user", to="auth.permission")),
            ],
            options={"db_table": "users"},
        ),
    ]

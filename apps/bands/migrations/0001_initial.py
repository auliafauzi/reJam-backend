from django.db import migrations, models
import django.contrib.postgres.fields
import django.db.models.deletion
import uuid
from django.conf import settings


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Band",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("nama", models.CharField(max_length=100)),
                ("genre", models.CharField(max_length=100)),
                ("kota", models.CharField(blank=True, default="", max_length=100)),
                ("kecamatan", models.CharField(blank=True, default="", max_length=100)),
                ("level", models.CharField(blank=True, choices=[("beginner","Beginner"),("intermediate","Intermediate"),("advanced","Advanced"),("professional","Professional")], default="", max_length=15)),
                ("vokalis", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="band_vokalis", to=settings.AUTH_USER_MODEL)),
                ("gitaris", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="band_gitaris", to=settings.AUTH_USER_MODEL)),
                ("bassist", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="band_bassist", to=settings.AUTH_USER_MODEL)),
                ("drummer", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="band_drummer", to=settings.AUTH_USER_MODEL)),
                ("rehersal_place", models.CharField(blank=True, default="", max_length=200)),
                ("rehersal_datetime", models.DateTimeField(blank=True, null=True)),
                ("songlist", django.contrib.postgres.fields.ArrayField(base_field=models.CharField(max_length=200), blank=True, default=list, size=None)),
                ("admin", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="admin_bands", to=settings.AUTH_USER_MODEL)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"db_table": "bands", "ordering": ["created_at"]},
        ),
        migrations.CreateModel(
            name="Conversation",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("band", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="conversations", to="bands.band")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="conversations", to=settings.AUTH_USER_MODEL)),
                ("has_replied", models.BooleanField(default=False)),
                ("invited_role", models.CharField(blank=True, default="", max_length=20)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"db_table": "conversations", "unique_together": {("band", "user")}},
        ),
    ]

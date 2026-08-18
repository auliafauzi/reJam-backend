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
            name="JamSession",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("nama", models.CharField(max_length=100)),
                ("genre", django.contrib.postgres.fields.ArrayField(base_field=models.CharField(max_length=50), blank=True, default=list, size=None)),
                ("kota", models.CharField(blank=True, default="", max_length=100)),
                ("kecamatan", models.CharField(blank=True, default="", max_length=100)),
                ("level", models.CharField(blank=True, choices=[("beginner","Beginner"),("early_intermediate","Early Intermediate"),("intermediate","Intermediate"),("advanced","Advanced")], default="", max_length=30)),
                ("vokalis", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="jam_session_vokalis", to=settings.AUTH_USER_MODEL)),
                ("gitaris", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="jam_session_gitaris", to=settings.AUTH_USER_MODEL)),
                ("bassist", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="jam_session_bassist", to=settings.AUTH_USER_MODEL)),
                ("drummer", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="jam_session_drummer", to=settings.AUTH_USER_MODEL)),
                ("rehersal_place", models.CharField(blank=True, default="", max_length=200)),
                ("rehersal_datetime", models.DateTimeField(blank=True, null=True)),
                ("rehearsal_preference", django.contrib.postgres.fields.ArrayField(base_field=models.CharField(max_length=50), blank=True, default=list, size=None)),
                ("songlist", django.contrib.postgres.fields.ArrayField(base_field=models.CharField(max_length=200), blank=True, default=list, size=None)),
                ("admin", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="admin_jam_sessions", to=settings.AUTH_USER_MODEL)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="created_jam_sessions", to=settings.AUTH_USER_MODEL)),
                ("delete_request", models.BooleanField(default=False)),
            ],
            options={"db_table": "jam_sessions", "ordering": ["created_at"]},
        ),
        migrations.CreateModel(
            name="Conversation",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("jam_session", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="conversations", to="jam_sessions.jamsession")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="conversations", to=settings.AUTH_USER_MODEL)),
                ("has_replied", models.BooleanField(default=False)),
                ("invited_role", models.CharField(blank=True, default="", max_length=20)),
                ("status", models.CharField(choices=[('pending', 'Pending'), ('accepted', 'Accepted'), ('declined', 'Declined'), ('negotiating', 'Negotiating'), ('waiting_payment', 'Waiting for Payment'), ('ready', 'Ready to Jam')], default='pending', max_length=15)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"db_table": "conversations", "unique_together": {("jam_session", "user")}},
        ),
        migrations.CreateModel(
            name="MessageTemplate",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ("scenario", models.CharField(choices=[('invitation', 'Invitation')], default='invitation', max_length=50)),
                ("order", models.PositiveIntegerField(default=0)),
                ("content", models.TextField(help_text='Available placeholders: {nama_panggung}, {nama_jam_session}, {role}, {kota}')),
            ],
            options={
                'db_table': 'message_templates',
                'ordering': ['scenario', 'order'],
            },
        ),
        migrations.CreateModel(
            name="Genre",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ("name", models.CharField(max_length=50, unique=True)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={
                'db_table': 'genres',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name="Instrument",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ("name", models.CharField(max_length=50, unique=True)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={
                'db_table': 'instruments',
                'ordering': ['name'],
            },
        ),
    ]
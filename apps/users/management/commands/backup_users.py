"""
Backup management command for Re:Jam.

Exports users (User model) along with their Django auth tokens, groups
and permissions into a portable JSON file that can be restored later
via `restore_users`.

Why not just `dumpdata`?
  * This command is more robust for a revamp where the app label changes
    (bands -> jam_sessions) and we still want a reliable snapshot of the
    real production users.
  * It uses `get_user_model()` so it works even if AUTH_USER_MODEL points
    to an app that gets renamed later.
  * It writes with indentation and plain Python objects (no serialised
    strings), making it easy to review.

Usage:
    python manage.py backup_users --output backups/users_backup.json

Security:
    The output file contains password hashes + auth tokens. Store it in a
    secure location and never commit it to git.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from rest_framework.authtoken.models import Token


class Command(BaseCommand):
    help = "Backup all users + auth tokens + groups/permissions to a JSON file."

    def add_arguments(self, parser):
        parser.add_argument(
            "--output",
            type=str,
            default="backups/users_backup.json",
            help="Path to output JSON file (relative to project root).",
        )

    def handle(self, *args, **options):
        User = get_user_model()
        output_path = Path(options["output"])
        output_path.parent.mkdir(parents=True, exist_ok=True)

        users = User.objects.prefetch_related("groups", "user_permissions").order_by("username")
        tokens = Token.objects.select_related("user").all()
        groups = Group.objects.all().order_by("name")
        permissions = Permission.objects.all().order_by("content_type__app_label", "codename")

        def _serialize_user(u):
            return {
                "username": u.username,
                "password": u.password,          # Django hash — preserves login
                "email": u.email,
                "first_name": u.first_name,
                "last_name": u.last_name,
                "is_staff": u.is_staff,
                "is_superuser": u.is_superuser,
                "is_active": u.is_active,
                "last_login": u.last_login.isoformat() if u.last_login else None,
                "groups": [g.name for g in u.groups.all()],
                "user_permissions": [
                    f"{p.content_type.app_label}.{p.codename}" for p in u.user_permissions.all()
                ],
                # Re:Jam custom profile fields
                "id": str(u.id),
                "avatar_color": u.avatar_color,
                "nama": u.nama,
                "phone": u.phone,
                "gender": u.gender,
                "nama_panggung": u.nama_panggung,
                "alatmusik": u.alatmusik,
                "alatmusik_utama": u.alatmusik_utama,
                "genre": u.genre,
                "genre_utama": u.genre_utama,
                "level": u.level,
                "performance_experience": u.performance_experience,
                "alamat": u.alamat,
                "kota": u.kota,
                "kecamatan": u.kecamatan,
                "alamat2": u.alamat2,
                "kota2": u.kota2,
                "kecamatan2": u.kecamatan2,
                "rehearsal_preference": u.rehearsal_preference,
                "onboarding_complete": u.onboarding_complete,
                "subscription": u.subscription,
                "payment": u.payment,
                "discount": str(u.discount),
                "is_terms_agreed": u.is_terms_agreed,
                "agreed_at": u.agreed_at.isoformat() if u.agreed_at else None,
            }

        def _serialize_token(t):
            return {
                "key": t.key,
                "username": t.user.username,
            }

        payload = {
            "format": "rejam-backup/v1",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "users": [_serialize_user(u) for u in users],
            "tokens": [_serialize_token(t) for t in tokens],
            "groups": [{"name": g.name, "permissions": [
                f"{p.content_type.app_label}.{p.codename}" for p in g.permissions.all()
            ]} for g in groups.prefetch_related("permissions")],
            # Full permission catalogue (so restore can create missing ones)
            "permission_catalog": [
                {
                    "codename": p.codename,
                    "name": p.name,
                    "app_label": p.content_type.app_label,
                    "model": p.content_type.model,
                }
                for p in permissions
            ],
        }

        try:
            with output_path.open("w", encoding="utf-8") as fh:
                json.dump(payload, fh, ensure_ascii=False, indent=2)
        except OSError as e:
            raise CommandError(f"Failed to write backup file: {e}")

        self.stdout.write(
            self.style.SUCCESS(
                f"✅ Backup saved → {output_path.resolve()} "
                f"({len(payload['users'])} users, {len(payload['tokens'])} tokens, "
                f"{len(payload['groups'])} groups)"
            )
        )
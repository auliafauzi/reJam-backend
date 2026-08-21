"""
Restore management command for Re:Jam.

Restores users + auth tokens + groups/permissions from a JSON file produced
by `backup_users`.

Key behaviours:
  * Idempotent — safe to run multiple times.
  * If a user already exists (by username OR email), it UPDATES profile
    fields but PRESERVES the existing password hash (so nothing breaks).
  * If a user is missing, it creates it WITH the backed-up password hash,
    preserving login.
  * Re-creates auth tokens so existing sessions keep working.
  * Re-creates groups/permissions from the "permission_catalog".

Usage:
    python manage.py restore_users --input backups/users_backup.json

Notes:
  * Run this AFTER `migrate` (so the schema exists) and ideally BEFORE any
    seed that would create demo users — otherwise demo users may take the
    same username/email.
"""

import json
from pathlib import Path

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand, CommandError
from rest_framework.authtoken.models import Token


class Command(BaseCommand):
    help = "Restore users + auth tokens + groups/permissions from backup JSON."

    def add_arguments(self, parser):
        parser.add_argument(
            "--input",
            type=str,
            default="backups/users_backup.json",
            help="Path to backup JSON file (relative to project root).",
        )

    def handle(self, *args, **options):
        User = get_user_model()
        input_path = Path(options["input"])

        if not input_path.exists():
            raise CommandError(f"Backup file not found: {input_path.resolve()}")

        try:
            with input_path.open("r", encoding="utf-8") as fh:
                payload = json.load(fh)
        except (json.JSONDecodeError, OSError) as e:
            raise CommandError(f"Failed to read backup file: {e}")

        if payload.get("format") != "rejam-backup/v1":
            raise CommandError("Unrecognised backup format. Expected rejam-backup/v1.")

        # ── 1. Groups ────────────────────────────────────────────────────────
        group_count = 0
        for g in payload.get("groups", []):
            group, created = Group.objects.get_or_create(name=g["name"])
            # Rebuild permission set from catalogue
            group.permissions.set(self._resolve_permissions(g["permissions"]))
            if created:
                group_count += 1

        # ── 2. Users ─────────────────────────────────────────────────────────
        users = payload.get("users", [])
        created_users = 0
        updated_users = 0
        for u in users:
            groups = [Group.objects.get_or_create(name=n)[0] for n in u.get("groups", [])]
            user_perms = self._resolve_permissions(u.get("user_permissions", []))

            existing = User.objects.filter(
                username=u["username"]
            ).first() or User.objects.filter(email=u["email"]).first()

            if existing:
                # Update profile fields but PRESERVE existing password hash.
                for field in (
                    "email", "first_name", "last_name", "is_staff", "is_superuser",
                    "is_active", "nama", "phone", "gender", "nama_panggung",
                    "alatmusik", "alatmusik_utama", "genre", "genre_utama",
                    "level", "performance_experience", "alamat", "kota",
                    "kecamatan", "alamat2", "kota2", "kecamatan2",
                    "rehearsal_preference", "onboarding_complete", "subscription",
                    "payment", "discount", "avatar_color", "is_terms_agreed",
                    "agreed_at",
                ):
                    if field in u and u[field] is not None:
                        setattr(existing, field, u[field])
                existing.groups.set(groups)
                existing.user_permissions.set(user_perms)
                existing.save()
                # Ensure sync of username by email
                if existing.username != u["username"] and existing.email == u["email"]:
                    existing.username = u["username"]
                    existing.save(update_fields=["username"])
                updated_users += 1
            else:
                # Create with backed-up password hash (preserves login).
                data = {k: v for k, v in u.items() if v is not None}
                data.pop("groups", None)
                data.pop("user_permissions", None)
                data.pop("id", None)
                new_user = User(**data)
                new_user.save()
                new_user.groups.set(groups)
                new_user.user_permissions.set(user_perms)
                created_users += 1

        # ── 3. Auth tokens ───────────────────────────────────────────────────
        token_count = 0
        for t in payload.get("tokens", []):
            user = User.objects.filter(username=t["username"]).first()
            if not user:
                continue
            _, created = Token.objects.get_or_create(key=t["key"], defaults={"user": user})
            if created:
                # Ensure token points at correct user even if key pre-existed
                tok = Token.objects.filter(key=t["key"]).first()
                if tok and tok.user != user:
                    tok.user = user
                    tok.save(update_fields=["user"])
                token_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"✅ Restore complete: {created_users} created, {updated_users} updated, "
                f"{token_count} tokens restored, {group_count} groups created."
            )
        )

    def _resolve_permissions(self, perm_strings):
        """Convert ['app_label.codename', ...] to Permission object set."""
        result = []
        for ps in perm_strings:
            try:
                app_label, codename = ps.split(".", 1)
            except ValueError:
                continue
            try:
                ct = ContentType.objects.get(app_label=app_label)
                perm = Permission.objects.get(content_type=ct, codename=codename)
                result.append(perm)
            except (ContentType.DoesNotExist, Permission.DoesNotExist):
                continue
        return result
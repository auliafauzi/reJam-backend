from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.jam_sessions.models import JamSession, Conversation, Genre, Instrument
from apps.messaging.models import Message

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with sample rejam data"

    def add_arguments(self, parser):
        # Kept for parity with docker-compose.yml (`seed --no-input || true`).
        parser.add_argument(
            "--no-input",
            action="store_true",
            help="Accepted for compatibility; seeding is non-interactive.",
        )

    def handle(self, *args, **options):
        # ── Genres ────────────────────────────────────────────
        genres = ["Indie Rock", "Jazz", "Funk", "Akustik", "Pop", "Metal", "Blues", "Rock", "Fusion"]
        for genre_name in genres:
            Genre.objects.get_or_create(name=genre_name, defaults={"is_active": True})
        self.stdout.write(f"  Seeded {len(genres)} genres")

        # ── Instruments ───────────────────────────────────────
        instruments = ["Gitar", "Bass", "Drum", "Vokal", "Keyboard", "Saksofon", "Biola", "Perkusi"]
        for instrument_name in instruments:
            Instrument.objects.get_or_create(name=instrument_name, defaults={"is_active": True})
        self.stdout.write(f"  Seeded {len(instruments)} instruments")

        # ── Users ─────────────────────────────────────────────
        david, created = User.objects.get_or_create(
            username="david",
            defaults={
                "email": "david@rejam.app",
                "nama": "David Santoso",
                "nama_panggung": "David",
                "gender": "M",
                "avatar_color": "#e74c3c",
                "alatmusik": ["vokal", "gitar"],
                "alatmusik_utama": "vokal",
                "genre": ["pop", "rock"],
                "genre_utama": "pop",
                "level": "intermediate",
                "kota": "Jakarta Selatan",
                "kecamatan": "Kebayoran Baru",
                "subscription": "free",
            },
        )
        if created:
            david.set_password("david123")
            david.save()
            self.stdout.write("  Created user: david / david123")

        # JamSession admin accounts
        admin_ballads, _ = User.objects.get_or_create(
            username="admin_ballads",
            defaults={
                "nama": "Admin The Ballads",
                "nama_panggung": "Ballads Admin",
                "avatar_color": "#8e44ad",
                "subscription": "pro",
            },
        )
        if _:
            admin_ballads.set_password("admin123")
            admin_ballads.save()

        admin_tiger, _ = User.objects.get_or_create(
            username="admin_tiger",
            defaults={
                "nama": "Admin Flying Tiger",
                "nama_panggung": "Tiger Admin",
                "avatar_color": "#2980b9",
                "subscription": "free",
            },
        )
        if _:
            admin_tiger.set_password("admin123")
            admin_tiger.save()

        admin_silhoutte, _ = User.objects.get_or_create(
            username="admin_silhoutte",
            defaults={
                "nama": "Admin Silhoutte",
                "nama_panggung": "Silhoutte Admin",
                "avatar_color": "#16a085",
                "subscription": "free",
            },
        )
        if _:
            admin_silhoutte.set_password("admin123")
            admin_silhoutte.save()

        # ── JamSessions ───────────────────────────────────────
        ballads, _ = JamSession.objects.get_or_create(
            nama="The Ballads",
            defaults={
                "genre": ["Pop", "Rock"],
                "kota": "Jakarta Selatan",
                "kecamatan": "Blok M",
                "level": "intermediate",
                "rehersal_place": "Studio Blok M",
                "songlist": ["Coldplay - Yellow", "Sheila On 7 - Kita", "Rizky Febian ft Adrian - Alamak"],
                "admin": admin_ballads,
                "vokalis": None,
            },
        )

        tiger, _ = JamSession.objects.get_or_create(
            nama="Flying Tiger",
            defaults={
                "genre": ["Indie Rock"],
                "kota": "Jakarta Selatan",
                "kecamatan": "Kemang",
                "level": "intermediate",
                "rehersal_place": "Studio Kemang",
                "songlist": [],
                "admin": admin_tiger,
            },
        )

        silhoutte, _ = JamSession.objects.get_or_create(
            nama="Silhoutte",
            defaults={
                "genre": ["Jazz", "Fusion"],
                "kota": "Jakarta Pusat",
                "kecamatan": "Menteng",
                "level": "advanced",
                "rehersal_place": "Studio Menteng",
                "songlist": [],
                "admin": admin_silhoutte,
            },
        )

        # ── Conversations & Messages ───────────────────────────
        seed_data = [
            (ballads, admin_ballads, david, "vokalis", [
                "Hi David, The Ballads tertarik untuk invite kamu untuk isi posisi vokal!",
                "Kita adalah band Pop/Rock amatir yang suka untuk cover lagu-lagu lokal maupun luar",
                "Rencana nya kita akan latihan hari Sabtu 20 Juni 2026 pukul 20:00 - 22:00 di sekitaran Blok M Jakarta Selatan",
                "Songlist saat ini:\nColdplay - Yellow\nSheila On 7 - Kita\nRizky Febian ft Adrian - Alamak",
                "Untuk songlist kita masih open untuk masukan ataupun kita remove dari list",
                "Gimana? Tertarik join?",
            ]),
            (tiger, admin_tiger, david, "vokalis", [
                "Hey David! Flying Tiger here. We play indie rock and are looking for a vocalist.",
                "We practice every Sunday at Kemang area. Interested?",
            ]),
            (silhoutte, admin_silhoutte, david, "vokalis", [
                "Halo David! Silhoutte adalah band jazz fusion yang sedang mencari vocalis baru.",
                "Kita latihan tiap Jumat malam di studio kawasan Menteng. Yuk gabung!",
            ]),
        ]

        for jam_session, admin_user, invitee, role, messages in seed_data:
            conv, conv_created = Conversation.objects.get_or_create(
                jam_session=jam_session, user=invitee,
                defaults={"invited_role": role, "has_replied": False},
            )
            if conv_created:
                for text in messages:
                    Message.objects.create(
                        conversation=conv,
                        sender=admin_user,
                        from_session_manager=True,
                        text=text,
                    )
            self.stdout.write(f"  Seeded conversation: {jam_session.nama} ↔ {invitee.username}")

        self.stdout.write(self.style.SUCCESS("✅ Seed complete!"))
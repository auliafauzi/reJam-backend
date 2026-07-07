from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html_join
from .models import User


def _chunked_line_display(items, chunk_size=5):
    lines = [
        ", ".join(items[i:i + chunk_size])
        for i in range(0, len(items), chunk_size)
    ]
    return format_html_join(
        "<br>", '<span style="white-space: nowrap;">{}</span>', ((line,) for line in lines)
    )

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_per_page = 8

    @admin.display(description="Genre")
    def genre_display(self, obj):
        return _chunked_line_display(obj.genre)
 
    @admin.display(description="Alat Musik")
    def alatmusik_display(self, obj):
        return _chunked_line_display(obj.alatmusik)

    # Every field on the User model except `groups` and `user_permissions`
    # (many-to-many fields — Django's list_display can't render these;
    # view them from a user's individual detail page instead).
    list_display = (
        # "id",
        "username",
        "nama",
        "email",
        "nama_panggung",
        "phone",        
        # "first_name",
        # "last_name",      
        # "avatar_color",
        "gender",
        "alatmusik_display",
        "alatmusik_utama",
        "genre_display",
        "genre_utama",
        "level",
        # "performance_experience",
        "alamat",
        "kota",
        "kecamatan",
        "alamat2",
        "kota2",
        "kecamatan2",
        "rehearsal_preference",
        "onboarding_complete",
        "is_staff",
        "is_active",
        "date_joined",
        "last_login",
        "is_superuser",      
        "subscription",
        "payment",
        "discount",
        "is_terms_agreed",
        "agreed_at",
    )

    list_filter = ("gender", "level", "subscription", "onboarding_complete", "kota", "kota2", "alatmusik_utama","genre_utama" ,"rehearsal_preference")
    search_fields = ("username", "nama", "nama_panggung", "email", "phone", "rehearsal_preference")

    fieldsets = BaseUserAdmin.fieldsets + (
        ("Profile", {
            "fields": ("nama", "phone", "gender", "nama_panggung", "avatar_color"),
        }),
        ("Music", {
            "fields": ("alatmusik", "alatmusik_utama", "genre", "genre_utama", "level", "performance_experience"),
        }),
        ("Lokasi Utama", {
            "fields": ("alamat", "kota", "kecamatan"),
        }),
        ("Lokasi Kedua", {
            "fields": ("alamat2", "kota2", "kecamatan2"),
        }),
        ("Onboarding & Subscription", {
            "fields": ("onboarding_complete", "is_terms_agreed", "agreed_at", "subscription", "payment", "discount"),
        }),
        ("Preferensi", {
            "fields": ("rehearsal_preference",),
        }),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("Profile", {
            "fields": ("nama", "phone", "email", "gender"),
        }),
    )
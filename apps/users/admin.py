from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_per_page = 10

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
        "alatmusik",
        "alatmusik_utama",
        "genre",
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

    list_filter = ("gender", "level", "subscription", "onboarding_complete", "performance_experience", "rehearsal_preference")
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
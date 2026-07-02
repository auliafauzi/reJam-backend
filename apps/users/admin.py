from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "nama", "email", "nama_panggung", "phone", "level", "kota", "rehearsal_preference","onboarding_complete", "gender","subscription","alatmusik", "alatmusik_utama", "genre", "genre_utama")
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

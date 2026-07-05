from django.contrib import admin

from .models import Provinsi, Kota, Kecamatan


@admin.register(Provinsi)
class ProvinsiAdmin(admin.ModelAdmin):
    list_display = ("kode", "nama")
    search_fields = ("kode", "nama")


@admin.register(Kota)
class KotaAdmin(admin.ModelAdmin):
    list_display = ("kode", "nama", "provinsi")
    list_filter = ("provinsi",)
    search_fields = ("kode", "nama")
    autocomplete_fields = ("provinsi",)


@admin.register(Kecamatan)
class KecamatanAdmin(admin.ModelAdmin):
    list_display = ("kode", "nama", "kota")
    list_filter = ("kota__provinsi",)
    search_fields = ("kode", "nama")
    autocomplete_fields = ("kota",)
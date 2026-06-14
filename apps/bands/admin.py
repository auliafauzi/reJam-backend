from django.contrib import admin
from .models import Band, Conversation


@admin.register(Band)
class BandAdmin(admin.ModelAdmin):
    list_display  = ["nama", "genre", "kota", "kecamatan", "level", "admin", "created_at"]
    search_fields = ["nama", "genre", "kota"]
    list_filter   = ["genre", "level"]
    autocomplete_fields = ["vokalis", "gitaris", "bassist", "drummer", "admin"]
    fieldsets = (
        ("Info", {"fields": ("nama", "genre", "kota", "kecamatan", "level", "admin")}),
        ("Members", {"fields": ("vokalis", "gitaris", "bassist", "drummer")}),
        ("Rehearsal", {"fields": ("rehersal_place", "rehersal_datetime")}),
        ("Songlist", {"fields": ("songlist",)}),
    )


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display  = ["band", "user", "invited_role", "has_replied", "created_at"]
    list_filter   = ["has_replied", "band"]
    search_fields = ["band__nama", "user__username", "user__nama_panggung"]
    readonly_fields = ["created_at", "updated_at"]

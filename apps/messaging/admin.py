from django.contrib import admin
from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display  = ["conversation", "sender", "from_band", "short_text", "created_at"]
    list_filter   = ["from_band"]
    search_fields = ["text", "sender__username", "conversation__band__nama"]
    readonly_fields = ["conversation", "sender", "from_band", "created_at"]

    def short_text(self, obj):
        return obj.text[:60] + ("…" if len(obj.text) > 60 else "")
    short_text.short_description = "Message"

from django.contrib import admin
from .models import Message, SupportConversation, SupportMessage


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display  = ["conversation", "sender", "from_session_manager", "short_text", "created_at"]
    list_filter   = ["from_session_manager"]
    search_fields = ["text", "sender__username", "conversation__jam_session__nama"]
    readonly_fields = ["conversation", "sender", "from_session_manager", "created_at"]

    def short_text(self, obj):
        return obj.text[:60] + ("…" if len(obj.text) > 60 else "")
    short_text.short_description = "Message"

@admin.register(SupportConversation)
class SupportConversationAdmin(admin.ModelAdmin):
    list_display = ["user", "topic", "is_unlocked", "created_at"]
    list_filter = ["topic", "is_unlocked"]
    search_fields = ["user__nama_panggung", "user__email"]


@admin.register(SupportMessage)
class SupportMessageAdmin(admin.ModelAdmin):
    list_display = ["conversation", "sender", "from_user", "text", "created_at"]
    list_filter = ["from_user"]
    search_fields = ["text", "sender__username"]
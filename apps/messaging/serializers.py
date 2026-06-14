from rest_framework import serializers
from .models import Message


class MessageSerializer(serializers.ModelSerializer):
    sender_nama       = serializers.CharField(source="sender.nama_panggung", read_only=True, default=None)
    sender_avatar     = serializers.CharField(source="sender.avatar_color", read_only=True, default=None)

    class Meta:
        model = Message
        fields = [
            "id", "conversation_id", "sender_id",
            "sender_nama", "sender_avatar",
            "from_band", "text", "created_at",
        ]
        read_only_fields = ["id", "created_at", "from_band", "sender_id"]

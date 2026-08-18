from rest_framework import serializers
from .models import Message, SupportConversation, SupportMessage


class MessageSerializer(serializers.ModelSerializer):
    sender_nama       = serializers.CharField(source="sender.nama_panggung", read_only=True, default=None)
    sender_avatar     = serializers.CharField(source="sender.avatar_color", read_only=True, default=None)

    class Meta:
        model = Message
        fields = [
            "id", "conversation_id", "sender_id",
            "sender_nama", "sender_avatar",
            "from_session_manager", "text", "created_at",
        ]
        read_only_fields = ["id", "created_at", "from_session_manager", "sender_id"]

class SupportMessageSerializer(serializers.ModelSerializer):
    sender_nama = serializers.CharField(source='sender.nama_panggung', read_only=True, default=None)

    class Meta:
        model = SupportMessage
        fields = ['id', 'sender_id', 'sender_nama', 'from_user', 'text', 'created_at']
        read_only_fields = ['id', 'created_at', 'from_user', 'sender_id']


class SupportConversationSerializer(serializers.ModelSerializer):
    messages = SupportMessageSerializer(many=True, read_only=True)
    user_nama = serializers.CharField(source='user.nama_panggung', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)

    class Meta:
        model = SupportConversation
        fields = [
            'id', 'user', 'user_nama', 'user_email',
            'topic', 'is_unlocked', 'messages', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'is_unlocked']
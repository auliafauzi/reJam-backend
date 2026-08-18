from rest_framework import serializers
from .models import JamSession, Conversation
from apps.users.serializers import UserBriefSerializer


class JamSessionSerializer(serializers.ModelSerializer):
    vokalis_detail    = UserBriefSerializer(source="vokalis", read_only=True)
    gitaris_detail    = UserBriefSerializer(source="gitaris", read_only=True)
    bassist_detail    = UserBriefSerializer(source="bassist", read_only=True)
    drummer_detail    = UserBriefSerializer(source="drummer", read_only=True)
    admin_detail      = UserBriefSerializer(source="admin", read_only=True)
    vokalis_nama      = serializers.CharField(source='vokalis.nama_panggung', read_only=True, default=None)
    gitaris_nama      = serializers.CharField(source='gitaris.nama_panggung', read_only=True, default=None)
    bassist_nama      = serializers.CharField(source='bassist.nama_panggung', read_only=True, default=None)
    drummer_nama      = serializers.CharField(source='drummer.nama_panggung', read_only=True, default=None)
    # Injected per-request
    unread_count      = serializers.SerializerMethodField()
    conversation_id   = serializers.SerializerMethodField()
    has_replied       = serializers.SerializerMethodField()
    conversation_status = serializers.SerializerMethodField()
    invited_role      = serializers.SerializerMethodField()

    class Meta:
        model = JamSession
        fields = [
            "id", "nama", "genre", "kota", "kecamatan", "level",
            "vokalis", "vokalis_detail", "vokalis_nama",
            "gitaris", "gitaris_detail", "gitaris_nama",
            "bassist", "bassist_detail", "bassist_nama",
            "drummer", "drummer_detail", "drummer_nama",
            "admin", "admin_detail",
            "rehersal_place", "rehersal_datetime",
            "songlist",
            "unread_count", "conversation_id", "has_replied",
            "conversation_status", "invited_role",
            "created_at", "updated_at", "created_by", "delete_request"
        ]
        read_only_fields = ["id", "created_at", "updated_at", "created_by"]

    def get_unread_count(self, obj):
        request = self.context.get("request")
        if not request:
            return 0
        try:
            conv = obj.conversations.get(user=request.user)
            if not conv.has_replied:
                return conv.messages.filter(from_session_manager=True).count()
        except Exception:
            pass
        return 0

    def get_conversation_id(self, obj):
        request = self.context.get("request")
        if not request:
            return None
        try:
            return str(obj.conversations.get(user=request.user).id)
        except Exception:
            return None

    def get_has_replied(self, obj):
        request = self.context.get("request")
        if not request:
            return False
        try:
            return obj.conversations.get(user=request.user).has_replied
        except Exception:
            return False

    def get_conversation_status(self, obj):
        request = self.context.get("request")
        if not request:
            return None
        try:
            return obj.conversations.get(user=request.user).status
        except Exception:
            return None

    def get_invited_role(self, obj):
        request = self.context.get("request")
        if not request:
            return None
        try:
            return obj.conversations.get(user=request.user).invited_role
        except Exception:
            return None


class JamSessionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = JamSession
        fields = [
            "nama", "genre", "kota", "kecamatan", "level",
            "vokalis", "gitaris", "bassist", "drummer",
            "rehersal_place", "rehersal_datetime", "songlist",
        ]


class ConversationSerializer(serializers.ModelSerializer):
    from apps.messaging.serializers import MessageSerializer
    jam_session_nama  = serializers.CharField(source="jam_session.nama", read_only=True)
    user_nama         = serializers.CharField(source="user.nama_panggung", read_only=True)
    messages          = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = [
            "id", "jam_session", "jam_session_nama", "user", "user_nama",
            "has_replied", "invited_role","status", "messages", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

class AdminConversationSerializer(serializers.ModelSerializer):
    from apps.messaging.serializers import MessageSerializer
    user_nama = serializers.CharField(source="user.nama_panggung", read_only=True)
    user_username = serializers.CharField(source="user.username", read_only=True)
    unread_count = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = [
            "id", "user", "user_nama", "user_username",
            "invited_role", "status", "has_replied",
            "unread_count", "created_at",
        ]

    def get_unread_count(self, obj):
        return obj.messages.filter(from_session_manager=False).count()


class AdminJamSessionSerializer(serializers.ModelSerializer):
    conversations = AdminConversationSerializer(many=True, read_only=True)

    class Meta:
        model = JamSession
        fields = [
            "id", "nama", "genre", "kota", "kecamatan",
            "level", "rehersal_place", "rehersal_datetime",
            "conversations",
        ]
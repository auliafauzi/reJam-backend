from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import JamSession, Conversation
from .serializers import JamSessionSerializer, JamSessionWriteSerializer, ConversationSerializer
from apps.messaging.models import Message
from .matchmaking import run_force_matchmaking


# ── JamSessions ────────────────────────────────────────────────────────────────

@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def jam_session_list(request):
    if request.method == "GET":
        if request.user.is_superuser:
            # Superadmin sees all jam sessions with all conversations
            from .serializers import AdminJamSessionSerializer
            jam_sessions = JamSession.objects.all().prefetch_related("conversations__messages")
            return Response(AdminJamSessionSerializer(jam_sessions, many=True).data)

        # Regular user sees their own inbox
        jam_session_ids = Conversation.objects.filter(user=request.user).values_list("jam_session_id", flat=True)
        jam_sessions = JamSession.objects.filter(id__in=jam_session_ids).prefetch_related("conversations")
        return Response(JamSessionSerializer(jam_sessions, many=True, context={"request": request}).data)

    if request.method == "POST":
        # 1. Validasi Keamanan: Pastikan user hanya punya 1 jam session
        if JamSession.objects.filter(created_by=request.user).exists():
            return Response(
                {"detail": "Satu user hanya dapat membuat 1 jam session, hapus jam session anda sebelumnya jika kamu ingin membuat jam session baru."},
                status=status.HTTP_400_BAD_REQUEST
                )
        serializer = JamSessionWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        instrumen = request.data.get("instrumen")
        role_mapping = {
            "Vokal": "vokalis",
            "Gitar": "gitaris",
            "Bass": "bassist",
            "Drum": "drummer"
        }
        
        jam_session_data = {"created_by": request.user}
        role_dipilih = ""
        
        if instrumen in role_mapping:
            role_field = role_mapping[instrumen]
            jam_session_data[role_field] = request.user
            role_dipilih = role_field # Menyimpan role yang dipilih untuk conversation
        
        # Simpan jam session
        jam_session = serializer.save(**jam_session_data)

        # --- TAMBAHKAN LOGIKA INI ---
        # Buat conversation otomatis untuk pemilik jam session agar mereka punya akses chat/interface
        try:
            Conversation.objects.create(
                jam_session=jam_session,
                user=request.user,
                invited_role=role_dipilih, # Menggunakan role yang dipilih saat create
                status="ready"             # Status 'ready' agar dianggap sudah aktif/siap
            )
        except Exception as e:
            # Log error ke console server agar Anda bisa melihat penyebabnya
            print(f"DEBUG ERROR: Gagal membuat conversation otomatis: {e}")
            # Kita tidak perlu mengembalikan error ke frontend di sini jika jam session sudah berhasil dibuat
        # ----------------------------

        return Response(JamSessionSerializer(jam_session, context={"request": request}).data, status=status.HTTP_201_CREATED)

@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def jam_session_detail(request, jam_session_id):
    try:
        jam_session = JamSession.objects.get(pk=jam_session_id)
    except JamSession.DoesNotExist:
        return Response({"error": "JamSession not found"}, status=404)

    if request.method == "GET":
        return Response(JamSessionSerializer(jam_session, context={"request": request}).data)

    if request.method == "PATCH":
        serializer = JamSessionWriteSerializer(jam_session, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(JamSessionSerializer(jam_session, context={"request": request}).data)

    jam_session.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ── Conversations (invite + open) ─────────────────────────────────────────────

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def invite_user(request, jam_session_id):
    """JamSession admin invites a user — creates a Conversation and seeds the opening messages."""
    try:
        jam_session = JamSession.objects.get(pk=jam_session_id)
    except JamSession.DoesNotExist:
        return Response({"error": "JamSession not found"}, status=404)

    if jam_session.admin != request.user:
        return Response({"error": "Only the jam session admin can invite users."}, status=403)

    user_id = request.data.get("user_id")
    invited_role = request.data.get("invited_role", "")
    opening_messages = request.data.get("opening_messages", [])

    from apps.users.models import User
    try:
        invitee = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=404)

    conv, created = Conversation.objects.get_or_create(
        jam_session=jam_session, user=invitee,
        defaults={"invited_role": invited_role},
    )

    # Seed opening messages from jam session admin side
    if created and opening_messages:
        for text in opening_messages:
            Message.objects.create(
                conversation=conv,
                sender=request.user,
                from_session_manager=True,
                text=text,
            )

    return Response(ConversationSerializer(conv).data, status=status.HTTP_201_CREATED if created else 200)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_conversation(request, jam_session_id):
    """Get the conversation between the current user and a jam session."""
    try:
        if request.user.is_superuser:
            conv_id = request.query_params.get("conv_id")
            if conv_id:
                conv = Conversation.objects.get(pk=conv_id, jam_session_id=jam_session_id)
            else:
                conv = Conversation.objects.filter(jam_session_id=jam_session_id).first()
        else:
            conv = Conversation.objects.get(jam_session_id=jam_session_id, user=request.user)
    except Conversation.DoesNotExist:
        return Response({"error": "Conversation not found"}, status=404)
    return Response(ConversationSerializer(conv).data)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def genre_list(request):
    from .models import Genre
    genres = Genre.objects.filter(is_active=True).values_list("name", flat=True)
    return Response(list(genres))


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def instrument_list(request):
    from .models import Instrument
    instruments = Instrument.objects.filter(is_active=True).values_list("name", flat=True)
    return Response(list(instruments))

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def request_jam_session_delete(request, jam_session_id):
    try:
        jam_session = JamSession.objects.get(pk=jam_session_id)
    except JamSession.DoesNotExist:
        return Response({"error": "JamSession not found"}, status=404)

    # Validasi: Hanya admin jam session yang boleh minta hapus
    if jam_session.created_by_id != request.user.id:
        return Response({"error": "Hanya creator jam session yang dapat mengajukan penghapusan."}, status=403)

    # Set status delete_request
    jam_session.delete_request = True
    jam_session.save()
    
    return Response({"message": "Request penghapusan telah dikirim ke admin."})

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def force_match(request, jam_session_id):
    try:
        jam_session = JamSession.objects.get(pk=jam_session_id)
    except JamSession.DoesNotExist:
        return Response({"error": "JamSession not found"}, status=404)

    if jam_session.created_by_id != request.user.id:
        return Response({"error": "Hanya creator jam session yang dapat force match."}, status=403)

    instrumen = request.data.get("instrumen")

    try:
        jam_session, user, role = run_force_matchmaking(jam_session, instrumen)
        return Response({"message": str(jam_session) + str(user) + str(role)})
    except:
        return Response({"message": str(jam_session) + str(user) + str(role)})
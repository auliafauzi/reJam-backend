from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Band, Conversation
from .serializers import BandSerializer, BandWriteSerializer, ConversationSerializer
from apps.messaging.models import Message
from .matchmaking import run_force_matchmaking


# ── Bands ─────────────────────────────────────────────────────────────────────

# @api_view(["GET", "POST"])
# @permission_classes([IsAuthenticated])
# def band_list(request):
#     if request.method == "GET":
#         if request.user.is_superuser:
#             # Superadmin sees all bands with all conversations
#             from .serializers import AdminBandSerializer
#             bands = Band.objects.all().prefetch_related("conversations__messages")
#             return Response(AdminBandSerializer(bands, many=True).data)

#         # Regular user sees their own inbox
#         band_ids = Conversation.objects.filter(user=request.user).values_list("band_id", flat=True)
#         bands = Band.objects.filter(id__in=band_ids).prefetch_related("conversations")
#         return Response(BandSerializer(bands, many=True, context={"request": request}).data)

#     if request.method == "POST":
#         # 1. Validasi Keamanan: Pastikan user hanya punya 1 band
#         if Band.objects.filter(created_by=request.user).exists():
#             return Response(
#                 {"detail": "Satu user hanya dapat membuat 1 band, hapus band anda sebelumnya jika kamu ingin membuat band baru."},
#                 status=status.HTTP_400_BAD_REQUEST
#                 )
#         serializer = BandWriteSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         band = serializer.save(created_by=request.user)
#         return Response(BandSerializer(band, context={"request": request}).data, status=status.HTTP_201_CREATED)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def band_list(request):
    if request.method == "GET":
        if request.user.is_superuser:
            # Superadmin sees all bands with all conversations
            from .serializers import AdminBandSerializer
            bands = Band.objects.all().prefetch_related("conversations__messages")
            return Response(AdminBandSerializer(bands, many=True).data)

        # Regular user sees their own inbox
        band_ids = Conversation.objects.filter(user=request.user).values_list("band_id", flat=True)
        bands = Band.objects.filter(id__in=band_ids).prefetch_related("conversations")
        return Response(BandSerializer(bands, many=True, context={"request": request}).data)

    if request.method == "POST":
        # 1. Validasi Keamanan: Pastikan user hanya punya 1 band
        if Band.objects.filter(created_by=request.user).exists():
            return Response(
                {"detail": "Satu user hanya dapat membuat 1 band, hapus band anda sebelumnya jika kamu ingin membuat band baru."},
                status=status.HTTP_400_BAD_REQUEST
                )
        serializer = BandWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        instrumen = request.data.get("instrumen")
        role_mapping = {
            "Vokal": "vokalis",
            "Gitar": "gitaris",
            "Bass": "bassist",
            "Drum": "drummer"
        }
        
        band_data = {"created_by": request.user}
        role_dipilih = "Failed Role"
        
        if instrumen in role_mapping:
            role_field = role_mapping[instrumen]
            band_data[role_field] = request.user
            role_dipilih = role_field # Menyimpan role yang dipilih untuk conversation
        
        # Simpan band
        band = serializer.save(**band_data)

        # --- TAMBAHKAN LOGIKA INI ---
        # Buat conversation otomatis untuk pemilik band agar mereka punya akses chat/interface
        # try:
        #     from .models import Conversation # Pastikan import ini ada
        
        #     Conversation.objects.create(
        #         band=band,
        #         user=request.user,
        #         invited_role=role_dipilih, # Menggunakan role yang dipilih saat create
        #         status="ready"             # Status 'ready' agar dianggap sudah aktif/siap
        #     )
        # except Exception as e:
        #     # Log error ke console server agar Anda bisa melihat penyebabnya
        #     print(f"DEBUG ERROR: Gagal membuat conversation otomatis: {e}")
        #     # Kita tidak perlu mengembalikan error ke frontend di sini jika band sudah berhasil dibuat
        # ----------------------------

        return Response(BandSerializer(band, context={"request": request}).data, status=status.HTTP_201_CREATED)

@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def band_detail(request, band_id):
    try:
        band = Band.objects.get(pk=band_id)
    except Band.DoesNotExist:
        return Response({"error": "Band not found"}, status=404)

    if request.method == "GET":
        return Response(BandSerializer(band, context={"request": request}).data)

    if request.method == "PATCH":
        serializer = BandWriteSerializer(band, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(BandSerializer(band, context={"request": request}).data)

    band.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ── Conversations (invite + open) ─────────────────────────────────────────────

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def invite_user(request, band_id):
    """Band admin invites a user — creates a Conversation and seeds the opening messages."""
    try:
        band = Band.objects.get(pk=band_id)
    except Band.DoesNotExist:
        return Response({"error": "Band not found"}, status=404)

    if band.admin != request.user:
        return Response({"error": "Only the band admin can invite users."}, status=403)

    user_id = request.data.get("user_id")
    invited_role = request.data.get("invited_role", "")
    opening_messages = request.data.get("opening_messages", [])

    from apps.users.models import User
    try:
        invitee = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=404)

    conv, created = Conversation.objects.get_or_create(
        band=band, user=invitee,
        defaults={"invited_role": invited_role},
    )

    # Seed opening messages from band admin side
    if created and opening_messages:
        for text in opening_messages:
            Message.objects.create(
                conversation=conv,
                sender=request.user,
                from_band=True,
                text=text,
            )

    return Response(ConversationSerializer(conv).data, status=status.HTTP_201_CREATED if created else 200)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_conversation(request, band_id):
    """Get the conversation between the current user and a band."""
    try:
        if request.user.is_superuser:
            conv_id = request.query_params.get("conv_id")
            if conv_id:
                conv = Conversation.objects.get(pk=conv_id, band_id=band_id)
            else:
                conv = Conversation.objects.filter(band_id=band_id).first()
        else:
            conv = Conversation.objects.get(band_id=band_id, user=request.user)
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
def request_band_delete(request, band_id):
    try:
        band = Band.objects.get(pk=band_id)
    except Band.DoesNotExist:
        return Response({"error": "Band not found"}, status=404)

    # Validasi: Hanya admin band yang boleh minta hapus
    # band = Band.objects.get(pk=band_id)
    if band.created_by_id != request.user.id:
        return Response({"error": "Hanya creator band yang dapat mengajukan penghapusan."}, status=403)
        # return Response({"error": f"Hanya admin band yang dapat mengajukan penghapusan. band.created_by_id={band.created_by_id}, request.user.id={request.user.id}"}, status=403)

    # Set status delete_request
    band.delete_request = True
    band.save()
    
    return Response({"message": "Request penghapusan telah dikirim ke admin."})
    # return Response({"message": f"Request penghapusan telah dikirim ke admin. band.created_by_id={band.created_by_id}, request.user.id={request.user.id}"})

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def force_match(request, band_id):
    try:
        band = Band.objects.get(pk=band_id)
    except Band.DoesNotExist:
        return Response({"error": "Band not found"}, status=404)

    if band.created_by_id != request.user.id:
        return Response({"error": "Hanya creator band yang dapat force match."}, status=403)

    instrumen = request.data.get("instrumen")

    # role_mapping = {
    #     "Vokal": "vokalis",
    #     "Gitar": "gitaris",
    #     "Bass": "bassist",
    #     "Drum": "drummer"
    # }
    
    # # Inisialisasi dictionary untuk menyimpan user di role yang dipilih
    # band_data = {"created_by": request.user}
    
    # if instrumen in role_mapping:
    #     role_field = role_mapping[instrumen]
    #     band_data[role_field] = request.user
    try:
        band, user, role = run_force_matchmaking(band, instrumen)
        # return Response({"message": "Force Match Success."})
        return Response({"message": str(band) + str(user) + str(role)})
    except:
        # return Response({"message": "Force Match Gagal."})
        return Response({"message": str(band) + str(user) + str(role)})




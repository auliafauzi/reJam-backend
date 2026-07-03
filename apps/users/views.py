from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token

from .serializers import (
    SignupSerializer,
    LoginSerializer,
    UserSerializer,
    OnboardingStep2Serializer,
    OnboardingStep3Serializer,
    OnboardingStep4Serializer,
    OnboardingStep5Serializer,
    OnboardingStep5bSerializer, 
    OnboardingStep6Serializer,
)


# ── AUTH ───────────────────────────────────────────────────────────────────────

@api_view(["POST"])
@permission_classes([AllowAny])
def signup(request):
    """Step 1: create account. Returns token + user so the frontend can
    immediately call the step-2…6 endpoints without a separate login."""
    serializer = SignupSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    token, _ = Token.objects.get_or_create(user=user)
    return Response(
        {"token": token.key, "user": UserSerializer(user).data},
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    # serializer = LoginSerializer(data=request.data)
    serializer = LoginSerializer(data={"identifier": request.data.get("identifier") or request.data.get("username"), "password": request.data.get("password")})
    serializer.is_valid(raise_exception=True)
    user = serializer.validated_data["user"]
    token, _ = Token.objects.get_or_create(user=user)
    return Response({"token": token.key, "user": UserSerializer(user).data})

@api_view(["POST"])
@permission_classes([AllowAny])
def delete_account(request):
    """Hard delete account based on identifier (email/phone) and password."""
    # Ambil data input mengikuti cara login aplikasi
    identifier = request.data.get("identifier") or request.data.get("username")
    password = request.data.get("password")

    # Validasi awal sebelum memanggil serializer
    if not identifier or not password:
        return Response(
            {"error": "Identifier (email/No.HP) dan password wajib diisi."},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Memanfaatkan LoginSerializer bawaan untuk mencocokkan user & password
    serializer = LoginSerializer(data={"identifier": identifier, "password": password})
    
    try:
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
    except Exception:
        # Jika is_valid gagal karena password salah atau user tidak ditemukan
        return Response(
            {"error": "Akun tidak tersedia di dalam sistem/sudah dihapus atau password salah."},
            status=status.HTTP_404_NOT_FOUND
        )

    try:
        # Lakukan hard delete pada objek user yang tervalidasi
        user.delete()
        return Response(
            {"message": "Akun dan seluruh data Anda telah berhasil dihapus permanen dari sistem reJam."},
            status=status.HTTP_200_OK
        )
    except Exception as e:
        return Response(
            {"error": "Gagal menghapus akun. Silakan coba beberapa saat lagi."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(["GET", "PATCH"])
@permission_classes([IsAuthenticated])
def me(request):
    if request.method == "GET":
        return Response(UserSerializer(request.user).data)

    serializer = UserSerializer(request.user, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout(request):
    request.user.auth_token.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ── ONBOARDING STEPS ──────────────────────────────────────────────────────────

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def onboarding_step2(request):
    """Instruments & genres.

    Expected payload:
    {
        "alatmusik": ["Gitar", "Bass"],
        "alatmusik_utama": "Gitar",
        "genre": ["Indie rock", "Jazz"],
        "genre_utama": "Indie rock"
    }
    """
    serializer = OnboardingStep2Serializer(
        request.user, data=request.data, partial=False
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(UserSerializer(request.user).data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def onboarding_step3(request):
    """Performance experience quiz.

    Expected payload: { "answer": "a" | "b" | "c" }
      a → pernah tampil di tempat publik
      b → pernah tampil di acara komunitas
      c → belum pernah tampil
    """
    serializer = OnboardingStep3Serializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.update(request.user, serializer.validated_data)
    return Response(UserSerializer(request.user).data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def onboarding_step4(request):
    """Skill level quiz.

    Expected payload: { "answer": "a" | "b" | "c" }
      a → advanced  (jamming via feeling, instant key change)
      b → intermediate (comfortable after practice)
      c → beginner  (still learning basics)
    """
    serializer = OnboardingStep4Serializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.update(request.user, serializer.validated_data)
    return Response(UserSerializer(request.user).data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def onboarding_step5(request):
    """Location preferences (up to 2 locations).

    Expected payload:
    {
        "kota": "Jakarta",
        "kecamatan": "Kebayoran Baru",
        "kota2": "Bandung",        // optional
        "kecamatan2": "Dago",      // optional
    }
    """
    serializer = OnboardingStep5Serializer(
        request.user, data=request.data, partial=True
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(UserSerializer(request.user).data)

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def onboarding_step5b(request):
    serializer = OnboardingStep5bSerializer(
        request.user, data=request.data, partial=True
    )
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    return Response(UserSerializer(user).data)

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def onboarding_step6(request):
    """Stage name — final onboarding step. Sets onboarding_complete=True.

    Expected payload: { "nama_panggung": "The Rocker" }
    """
    serializer = OnboardingStep6Serializer(
        request.user, data=request.data, partial=False
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK)

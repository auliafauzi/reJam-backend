from rest_framework import generics
from rest_framework.permissions import AllowAny

from .serializers import TesterSignupSerializer


class TesterSignupCreateView(generics.CreateAPIView):
    """
    POST /api/testers/join/
    Public endpoint — no auth required, since this is for people who don't
    have the app yet and are signing up to become testers.
    """
    serializer_class = TesterSignupSerializer
    permission_classes = [AllowAny]

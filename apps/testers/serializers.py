from rest_framework import serializers

from .models import TesterSignup


class TesterSignupSerializer(serializers.ModelSerializer):
    class Meta:
        model = TesterSignup
        fields = ["name", "whatsapp", "platform", "email"]

    def validate(self, attrs):
        if attrs.get("platform") == TesterSignup.Platform.ANDROID and not attrs.get("email"):
            raise serializers.ValidationError(
                {"email": "Email wajib diisi untuk tester Android."}
            )
        return attrs

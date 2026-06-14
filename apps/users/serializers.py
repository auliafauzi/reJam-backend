from django.contrib.auth import authenticate
from rest_framework import serializers
from .models import User


# ── LEVEL MAPPING ──────────────────────────────────────────────────────────────
# Maps the quiz2 answer values from the HTML (a/b/c) to User.Level choices.
SKILL_LEVEL_MAP = {
    "a": User.Level.ADVANCED,       # Jamming via feeling, instant key change
    "b": User.Level.INTERMEDIATE,   # Comfortable after practice
    "c": User.Level.BEGINNER,       # Still learning basics
}

PERFORMANCE_MAP = {
    "a": User.PerformanceExperience.PUBLIC,
    "b": User.PerformanceExperience.COMMUNITY,
    "c": User.PerformanceExperience.NEVER,
}


class SignupSerializer(serializers.ModelSerializer):
    """Step 1 — account creation."""
    password = serializers.CharField(write_only=True, min_length=6)
    phone = serializers.CharField(required=False, allow_blank=True, default="")

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "password",
            "nama", "phone", "gender", "avatar_color",
        ]
        read_only_fields = ["id"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data["username"], password=data["password"])
        if not user:
            raise serializers.ValidationError("Invalid credentials.")
        if not user.is_active:
            raise serializers.ValidationError("Account is disabled.")
        data["user"] = user
        return data


class OnboardingStep2Serializer(serializers.ModelSerializer):
    """Step 2 — instruments & genres."""

    class Meta:
        model = User
        fields = [
            "alatmusik",
            "alatmusik_utama",
            "genre",
            "genre_utama",
        ]

    def validate_alatmusik(self, value):
        if not value:
            raise serializers.ValidationError("Pilih minimal satu instrumen.")
        return value

    def validate_genre(self, value):
        if not value:
            raise serializers.ValidationError("Pilih minimal satu genre.")
        return value


class OnboardingStep3Serializer(serializers.Serializer):
    """Step 3 — performance experience quiz (maps HTML answer a/b/c → model)."""
    answer = serializers.ChoiceField(choices=["a", "b", "c"])

    def update(self, instance, validated_data):
        instance.performance_experience = PERFORMANCE_MAP[validated_data["answer"]]
        instance.save(update_fields=["performance_experience"])
        return instance


class OnboardingStep4Serializer(serializers.Serializer):
    """Step 4 — skill level quiz (maps HTML answer a/b/c → model)."""
    answer = serializers.ChoiceField(choices=["a", "b", "c"])

    def update(self, instance, validated_data):
        instance.level = SKILL_LEVEL_MAP[validated_data["answer"]]
        instance.save(update_fields=["level"])
        return instance


class OnboardingStep5Serializer(serializers.ModelSerializer):
    """Step 5 — location (up to 2 locations)."""
    direct_access = serializers.BooleanField(default=True)
    direct_access2 = serializers.BooleanField(default=True)

    class Meta:
        model = User
        fields = [
            "kota", "kecamatan", "direct_access",
            "kota2", "kecamatan2", "direct_access2",
        ]

    def validate_kota(self, value):
        if not value:
            raise serializers.ValidationError("Kota wajib diisi.")
        return value


class OnboardingStep6Serializer(serializers.ModelSerializer):
    """Step 6 — stage name; also marks onboarding as complete."""

    class Meta:
        model = User
        fields = ["nama_panggung"]

    def validate_nama_panggung(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Nama panggung wajib diisi.")
        return value.strip()

    def update(self, instance, validated_data):
        instance.nama_panggung = validated_data["nama_panggung"]
        instance.onboarding_complete = True
        instance.save(update_fields=["nama_panggung", "onboarding_complete"])
        return instance


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id", "username", "email", "avatar_color",
            "nama", "phone", "gender", "nama_panggung",
            "alatmusik", "alatmusik_utama",
            "genre", "genre_utama", "level",
            "performance_experience",
            "alamat", "kota", "kecamatan", "direct_access",
            "alamat2", "kota2", "kecamatan2", "direct_access2",
            "onboarding_complete",
            "subscription", "payment", "discount",
            "date_joined",
        ]
        read_only_fields = ["id", "date_joined", "subscription", "payment", "discount"]


class UserBriefSerializer(serializers.ModelSerializer):
    """Lightweight serializer for embedding inside Band responses."""
    class Meta:
        model = User
        fields = ["id", "username", "nama_panggung", "avatar_color", "alatmusik_utama", "level"]

from django.contrib.auth import authenticate
from rest_framework import serializers
from .models import User


# ── LEVEL MAPPING ──────────────────────────────────────────────────────────────
# Maps the quiz2 answer values from the HTML (a/b/c) to User.Level choices.
LEVEL_MATRIX = {
    ("a", "a"): User.Level.ADVANCED,
    ("b", "a"): User.Level.INTERMEDIATE,
    ("c", "a"): User.Level.INTERMEDIATE,
    ("a", "b"): User.Level.INTERMEDIATE,
    ("b", "b"): User.Level.EARLY_INTERMEDIATE,
    ("c", "b"): User.Level.EARLY_INTERMEDIATE,
    ("a", "c"): User.Level.EARLY_INTERMEDIATE,
    ("b", "c"): User.Level.BEGINNER,
    ("c", "c"): User.Level.BEGINNER,
}

PERFORMANCE_MAP = {
    "a": User.PerformanceExperience.PUBLIC,
    "b": User.PerformanceExperience.COMMUNITY,
    "c": User.PerformanceExperience.NEVER,
}


# class SignupSerializer(serializers.ModelSerializer):
#     """Step 1 — account creation."""
#     password = serializers.CharField(write_only=True, min_length=6)
#     phone = serializers.CharField(required=False, allow_blank=True, default="")

#     class Meta:
#         model = User
#         fields = [
#             "id", "username", "email", "password",
#             "nama", "phone", "gender", "avatar_color",
#         ]
#         read_only_fields = ["id"]

#     def create(self, validated_data):
#         password = validated_data.pop("password")
#         user = User(**validated_data)
#         user.set_password(password)
#         user.save()
#         return user

class SignupSerializer(serializers.ModelSerializer):
    """Step 1 — account creation."""
    password = serializers.CharField(write_only=True, min_length=6)
    phone = serializers.CharField(required=False, allow_blank=True, default="")

    class Meta:
        model = User
        fields = [
            "id", "email", "password",
            "nama", "phone", "gender", "avatar_color",
        ]
        read_only_fields = ["id"]

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email ini sudah terdaftar.")
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        # Use email as username to satisfy Django's AbstractUser requirement
        validated_data["username"] = validated_data["email"]
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def validate_phone(self, value):
        if value and User.objects.filter(phone=value).exists():
            raise serializers.ValidationError("Nomor telepon ini sudah terdaftar.")
        return value

# class LoginSerializer(serializers.Serializer):
#     username = serializers.CharField()
#     password = serializers.CharField(write_only=True)

#     def validate(self, data):
#         user = authenticate(username=data["username"], password=data["password"])
#         if not user:
#             raise serializers.ValidationError("Invalid credentials.")
#         if not user.is_active:
#             raise serializers.ValidationError("Account is disabled.")
#         data["user"] = user
#         return data

class LoginSerializer(serializers.Serializer):
    identifier = serializers.CharField()  # email or phone
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        identifier = data["identifier"]
        password = data["password"]

        # Find user by email or phone
        user = None
        try:
            user_obj = User.objects.get(email=identifier)
            user = authenticate(username=user_obj.username, password=password)
        except User.DoesNotExist:
            pass

        if not user:
            try:
                user_obj = User.objects.get(phone=identifier)
                user = authenticate(username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass

        if not user:
            raise serializers.ValidationError("Email/nomor telepon atau kata sandi salah.")
        if not user.is_active:
            raise serializers.ValidationError("Akun ini telah dinonaktifkan.")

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


# class OnboardingStep3Serializer(serializers.Serializer):
#     """Step 3 — performance experience quiz (maps HTML answer a/b/c → model)."""
#     answer = serializers.ChoiceField(choices=["a", "b", "c"])

#     def update(self, instance, validated_data):
#         instance.performance_experience = PERFORMANCE_MAP[validated_data["answer"]]
#         instance.save(update_fields=["performance_experience"])
#         return instance

class OnboardingStep3Serializer(serializers.Serializer):
    """Step 3 — performance experience quiz (stores answer, level calculated in step 4)."""
    answer = serializers.ChoiceField(choices=["a", "b", "c"])

    def update(self, instance, validated_data):
        instance.performance_experience = PERFORMANCE_MAP[validated_data["answer"]]
        instance.save(update_fields=["performance_experience"])
        return instance

# class OnboardingStep4Serializer(serializers.Serializer):
#     """Step 4 — skill level quiz (maps HTML answer a/b/c → model)."""
#     answer = serializers.ChoiceField(choices=["a", "b", "c"])

#     def update(self, instance, validated_data):
#         instance.level = SKILL_LEVEL_MAP[validated_data["answer"]]
#         instance.save(update_fields=["level"])
#         return instance

class OnboardingStep4Serializer(serializers.Serializer):
    """Step 4 — skill level quiz. Combines quiz1 + quiz2 to calculate level via matrix."""
    quiz1 = serializers.ChoiceField(choices=["a", "b", "c"])
    quiz2 = serializers.ChoiceField(choices=["a", "b", "c"])

    def update(self, instance, validated_data):
        quiz1 = validated_data["quiz1"]
        quiz2 = validated_data["quiz2"]
        instance.level = LEVEL_MATRIX.get((quiz1, quiz2), User.Level.BEGINNER)
        instance.save(update_fields=["level"])
        return instance

class OnboardingStep5Serializer(serializers.ModelSerializer):
    """Step 5 — location (up to 2 locations)."""

    class Meta:
        model = User
        fields = [
            "kota", "kecamatan",
            "kota2", "kecamatan2",
        ]

    def validate_kota(self, value):
        if not value:
            raise serializers.ValidationError("Kota wajib diisi.")
        return value

class OnboardingStep5bSerializer(serializers.Serializer):
    """Step 5b — rehearsal time preference."""
    VALID_CHOICES = [
        "weekdays_after_office",
        "weekend_morning",
        "weekend_evening",
    ]
    rehearsal_preference = serializers.ListField(
        child=serializers.ChoiceField(choices=VALID_CHOICES),
        min_length=1,
        error_messages={"min_length": "Pilih minimal satu preferensi waktu latihan."}
    )

    def update(self, instance, validated_data):
        instance.rehearsal_preference = validated_data["rehearsal_preference"]
        instance.save(update_fields=["rehearsal_preference"])
        return instance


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
            "id", "email", "avatar_color",
            "nama", "phone", "gender", "nama_panggung",
            "alatmusik", "alatmusik_utama",
            "genre", "genre_utama", "level",
            "performance_experience",
            "alamat", "kota", "kecamatan",
            "alamat2", "kota2", "kecamatan2",
            "rehearsal_preference",
            "onboarding_complete",
            "subscription", "payment", "discount",
            "date_joined", "is_superuser",
        ]
        read_only_fields = ["id", "email", "phone", "nama", "date_joined", "subscription", "payment", "discount", "is_superuser"]

    def validate_email(self, value):
        if User.objects.filter(email=value).exclude(pk=self.instance.pk).exists():
            raise serializers.ValidationError("Email ini sudah digunakan akun lain.")
        return value

    def validate_phone(self, value):
        if value and User.objects.filter(phone=value).exclude(pk=self.instance.pk).exists():
            raise serializers.ValidationError("Nomor telepon ini sudah digunakan akun lain.")
        return value

    def update(self, instance, validated_data):
        if 'email' in validated_data:
            validated_data['username'] = validated_data['email']
        return super().update(instance, validated_data)


class UserBriefSerializer(serializers.ModelSerializer):
    """Lightweight serializer for embedding inside Band responses."""
    class Meta:
        model = User
        fields = ["id", "nama_panggung", "avatar_color", "alatmusik_utama", "level"]

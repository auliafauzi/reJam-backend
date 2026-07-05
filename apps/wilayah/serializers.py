from rest_framework import serializers

from .models import Provinsi, Kota, Kecamatan


class ProvinsiSerializer(serializers.ModelSerializer):
    class Meta:
        model = Provinsi
        fields = ["kode", "nama"]


class KotaSerializer(serializers.ModelSerializer):
    provinsi = serializers.CharField(source="provinsi_id", read_only=True)

    class Meta:
        model = Kota
        fields = ["kode", "nama", "provinsi"]


class KecamatanSerializer(serializers.ModelSerializer):
    kota = serializers.CharField(source="kota_id", read_only=True)

    class Meta:
        model = Kecamatan
        fields = ["kode", "nama", "kota"]

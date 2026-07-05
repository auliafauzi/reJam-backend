from rest_framework import generics
from rest_framework.permissions import AllowAny

from .models import Provinsi, Kota, Kecamatan
from .serializers import ProvinsiSerializer, KotaSerializer, KecamatanSerializer


class ProvinsiListView(generics.ListAPIView):
    """
    GET /api/wilayah/provinsi/
    Full list of provinces (34 records) — small enough to return unpaginated.
    """
    queryset = Provinsi.objects.all()
    serializer_class = ProvinsiSerializer
    permission_classes = [AllowAny]
    pagination_class = None


class KotaListView(generics.ListAPIView):
    """
    GET /api/wilayah/kota/
    GET /api/wilayah/kota/?provinsi=<kode_provinsi>
    Optionally filtered by province. Unpaginated — intended for dropdowns.
    """
    serializer_class = KotaSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        queryset = Kota.objects.all()
        provinsi_kode = self.request.query_params.get("provinsi")
        if provinsi_kode:
            queryset = queryset.filter(provinsi_id=provinsi_kode)
        return queryset


class KecamatanListView(generics.ListAPIView):
    """
    GET /api/wilayah/kecamatan/?kota=<kode_kota>
    Filtered by kota — kota is effectively required in practice, since an
    unfiltered list would return all 7,215 records.
    """
    serializer_class = KecamatanSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        queryset = Kecamatan.objects.all()
        kota_kode = self.request.query_params.get("kota")
        if kota_kode:
            queryset = queryset.filter(kota_id=kota_kode)
        return queryset

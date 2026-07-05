from django.urls import path

from .views import ProvinsiListView, KotaListView, KecamatanListView

urlpatterns = [
    path("provinsi/", ProvinsiListView.as_view(), name="wilayah-provinsi-list"),
    path("kota/", KotaListView.as_view(), name="wilayah-kota-list"),
    path("kecamatan/", KecamatanListView.as_view(), name="wilayah-kecamatan-list"),
]

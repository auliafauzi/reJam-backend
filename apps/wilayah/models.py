from django.db import models


class Provinsi(models.Model):
    kode = models.CharField(max_length=2, primary_key=True)
    nama = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Provinsi"
        verbose_name_plural = "Provinsi"
        ordering = ["nama"]

    def __str__(self):
        return self.nama


class Kota(models.Model):
    kode = models.CharField(max_length=4, primary_key=True)
    provinsi = models.ForeignKey(
        Provinsi, on_delete=models.PROTECT, related_name="kota_set"
    )
    nama = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Kota"
        verbose_name_plural = "Kota"
        ordering = ["nama"]

    def __str__(self):
        return self.nama


class Kecamatan(models.Model):
    kode = models.CharField(max_length=7, primary_key=True)
    kota = models.ForeignKey(
        Kota, on_delete=models.PROTECT, related_name="kecamatan_set"
    )
    nama = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Kecamatan"
        verbose_name_plural = "Kecamatan"
        ordering = ["nama"]

    def __str__(self):
        return self.nama
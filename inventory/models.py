"""
Models untuk Fastprint Product Management.
3 tabel dengan relasi FK sesuai requirement.
"""
from django.db import models


class Kategori(models.Model):
    """Tabel kategori produk."""
    id_kategori = models.IntegerField(primary_key=True)
    nama_kategori = models.CharField(max_length=100)

    class Meta:
        db_table = 'kategori'
        verbose_name = 'Kategori'
        verbose_name_plural = 'Kategori'

    def __str__(self):
        return self.nama_kategori


class Status(models.Model):
    """Tabel status produk."""
    id_status = models.IntegerField(primary_key=True)
    nama_status = models.CharField(max_length=50)

    class Meta:
        db_table = 'status'
        verbose_name = 'Status'
        verbose_name_plural = 'Status'

    def __str__(self):
        return self.nama_status


class Produk(models.Model):
    """Tabel produk dengan FK ke Kategori dan Status."""
    id_produk = models.IntegerField(primary_key=True)
    nama_produk = models.CharField(max_length=255)
    harga = models.BigIntegerField(default=0)
    brand = models.CharField(max_length=100, blank=True, default='')
    color = models.CharField(max_length=50, blank=True, default='')
    stock = models.IntegerField(default=0)
    image_url = models.URLField(blank=True, default='')
    kategori = models.ForeignKey(
        Kategori,
        on_delete=models.PROTECT,
        related_name='produk_set'
    )
    status = models.ForeignKey(
        Status,
        on_delete=models.PROTECT,
        related_name='produk_set'
    )

    class Meta:
        db_table = 'produk'
        verbose_name = 'Produk'
        verbose_name_plural = 'Produk'
        ordering = ['nama_produk']

    def __str__(self):
        return self.nama_produk

    @property
    def harga_formatted(self):
        """Format harga ke Rupiah: 12500 → Rp12.500"""
        return f"Rp{self.harga:,.0f}".replace(",", ".")

    @property
    def is_bisa_dijual(self):
        """Cek apakah produk bisa dijual."""
        return self.status.nama_status.lower() == 'bisa dijual'

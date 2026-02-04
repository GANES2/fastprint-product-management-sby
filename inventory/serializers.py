"""
Serializers untuk Fastprint Product Management.
Menggunakan Django REST Framework untuk API endpoints.
"""
from rest_framework import serializers
from .models import Produk, Kategori, Status


class KategoriSerializer(serializers.ModelSerializer):
    """Serializer untuk model Kategori."""

    class Meta:
        model = Kategori
        fields = ['id_kategori', 'nama_kategori']


class StatusSerializer(serializers.ModelSerializer):
    """Serializer untuk model Status."""

    class Meta:
        model = Status
        fields = ['id_status', 'nama_status']


class ProdukSerializer(serializers.ModelSerializer):
    """Serializer untuk model Produk dengan nested relations."""

    kategori = KategoriSerializer(read_only=True)
    status = StatusSerializer(read_only=True)
    harga_formatted = serializers.CharField(read_only=True)
    is_bisa_dijual = serializers.BooleanField(read_only=True)

    class Meta:
        model = Produk
        fields = [
            'id_produk', 'nama_produk', 'harga', 'harga_formatted',
            'kategori', 'status', 'is_bisa_dijual'
        ]
        read_only_fields = ['id_produk']

    def create(self, validated_data):
        """Custom create untuk handle nested data."""
        kategori_data = self.initial_data.get('kategori')
        status_data = self.initial_data.get('status')

        if kategori_data:
            kategori, _ = Kategori.objects.get_or_create(**kategori_data)
            validated_data['kategori'] = kategori

        if status_data:
            status, _ = Status.objects.get_or_create(**status_data)
            validated_data['status'] = status

        return super().create(validated_data)

    def update(self, instance, validated_data):
        """Custom update untuk handle nested data."""
        kategori_data = self.initial_data.get('kategori')
        status_data = self.initial_data.get('status')

        if kategori_data:
            kategori, _ = Kategori.objects.get_or_create(**kategori_data)
            validated_data['kategori'] = kategori

        if status_data:
            status, _ = Status.objects.get_or_create(**status_data)
            validated_data['status'] = status

        return super().update(instance, validated_data)

"""
Management command untuk sync data dari Fastprint API.
Usage: python manage.py sync_fastprint
"""
from django.core.management.base import BaseCommand
from inventory.services.fastprint_api import sync_products_from_api


class Command(BaseCommand):
    help = 'Sync produk dari Fastprint API ke database'

    def handle(self, *args, **options):
        self.stdout.write('Memulai sync dari Fastprint API...')
        self.stdout.write('-' * 40)
        
        result = sync_products_from_api()
        
        if result['success']:
            self.stdout.write(self.style.SUCCESS(
                f"Sync berhasil!"
            ))
            self.stdout.write(f"  - Produk baru    : {result['created']}")
            self.stdout.write(f"  - Produk diupdate: {result['updated']}")
            self.stdout.write(f"  - Total          : {result['total']}")
        else:
            self.stdout.write(self.style.ERROR(
                f"Sync gagal: {result['error']}"
            ))
        
        self.stdout.write('-' * 40)

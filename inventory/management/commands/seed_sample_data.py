from django.core.management.base import BaseCommand
from inventory.models import Kategori, Status, Produk


class Command(BaseCommand):
    help = 'Seed database with sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Seeding sample data...')

        # Create categories
        categories_data = [
            {'id_kategori': 1, 'nama_kategori': 'Kaos'},
            {'id_kategori': 2, 'nama_kategori': 'Kemeja'},
            {'id_kategori': 3, 'nama_kategori': 'Jaket'},
            {'id_kategori': 4, 'nama_kategori': 'Celana'},
        ]

        for cat_data in categories_data:
            Kategori.objects.get_or_create(
                id_kategori=cat_data['id_kategori'],
                defaults={'nama_kategori': cat_data['nama_kategori']}
            )

        # Create statuses
        statuses_data = [
            {'id_status': 1, 'nama_status': 'Bisa Dijual'},
            {'id_status': 2, 'nama_status': 'Tidak Bisa Dijual'},
            {'id_status': 3, 'nama_status': 'Pre Order'},
        ]

        for status_data in statuses_data:
            Status.objects.get_or_create(
                id_status=status_data['id_status'],
                defaults={'nama_status': status_data['nama_status']}
            )

        # Create sample products
        products_data = [
            {
                'id_produk': 1,
                'nama_produk': 'Kaos Polos Hitam',
                'harga': 75000,
                'brand': 'Uniqlo',
                'color': 'Hitam',
                'stock': 50,
                'image_url': 'https://example.com/kaos-hitam.jpg',
                'kategori_id': 1,
                'status_id': 1,
            },
            {
                'id_produk': 2,
                'nama_produk': 'Kemeja Formal Putih',
                'harga': 150000,
                'brand': 'H&M',
                'color': 'Putih',
                'stock': 25,
                'image_url': 'https://example.com/kemeja-putih.jpg',
                'kategori_id': 2,
                'status_id': 1,
            },
            {
                'id_produk': 3,
                'nama_produk': 'Jaket Bomber Navy',
                'harga': 250000,
                'brand': 'Zara',
                'color': 'Navy',
                'stock': 15,
                'image_url': 'https://example.com/jaket-navy.jpg',
                'kategori_id': 3,
                'status_id': 1,
            },
            {
                'id_produk': 4,
                'nama_produk': 'Celana Jeans Slim Fit',
                'harga': 200000,
                'brand': 'Levi\'s',
                'color': 'Biru',
                'stock': 30,
                'image_url': 'https://example.com/celana-jeans.jpg',
                'kategori_id': 4,
                'status_id': 1,
            },
            {
                'id_produk': 5,
                'nama_produk': 'Kaos Lengan Panjang Abu',
                'harga': 85000,
                'brand': 'Uniqlo',
                'color': 'Abu-abu',
                'stock': 0,
                'image_url': 'https://example.com/kaos-abu.jpg',
                'kategori_id': 1,
                'status_id': 2,  # Tidak bisa dijual
            },
        ]

        for prod_data in products_data:
            kategori = Kategori.objects.get(id_kategori=prod_data['kategori_id'])
            status = Status.objects.get(id_status=prod_data['status_id'])

            Produk.objects.get_or_create(
                id_produk=prod_data['id_produk'],
                defaults={
                    'nama_produk': prod_data['nama_produk'],
                    'harga': prod_data['harga'],
                    'brand': prod_data['brand'],
                    'color': prod_data['color'],
                    'stock': prod_data['stock'],
                    'image_url': prod_data['image_url'],
                    'kategori': kategori,
                    'status': status,
                }
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully seeded database with:\n'
                f'- {len(categories_data)} categories\n'
                f'- {len(statuses_data)} statuses\n'
                f'- {len(products_data)} products'
            )
        )

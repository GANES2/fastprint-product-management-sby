#!/usr/bin/env python
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from inventory.models import Produk, Status

print("=== STATUS ENTRIES ===")
for s in Status.objects.all().order_by("id_status"):
    print(f"{s.id_status}: {s.nama_status}")

print("\n=== BISADIJUAL FILTER TEST ===")

total = Produk.objects.count()
bisa = Produk.objects.filter(status__nama_status__iexact="bisa dijual")

print(f"Total products: {total}")
print(f"Bisa dijual: {bisa.count()}")

if bisa.count() > 0:
    print("✅ Filter working correctly!")
    print("\nSample bisa dijual products:")
    for p in bisa[:3]:
        print(f"  - {p.nama_produk[:40]}...")
else:
    print("❌ Filter not working - no products found")

print("\n=== ALL PRODUCTS STATUS DISTRIBUTION ===")
status_counts = {}
for p in Produk.objects.select_related('status'):
    status_name = p.status.nama_status
    status_counts[status_name] = status_counts.get(status_name, 0) + 1

for status, count in status_counts.items():
    print(f"  {status}: {count} products")

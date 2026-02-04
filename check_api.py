#!/usr/bin/env python
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from inventory.services.fastprint_api import fetch_products_from_api

def main():
    print("Checking API response...")
    result = fetch_products_from_api()

    if result.get('success'):
        data = result['data']
        print(f"✅ API returned {len(data)} items")

        # Check status values
        status_counts = {}
        for item in data:
            status = item.get('status', 'unknown')
            status_counts[status] = status_counts.get(status, 0) + 1

        print("\nStatus distribution:")
        for status, count in status_counts.items():
            print(f"  '{status}': {count} items")

        print("\nSample products:")
        for i, item in enumerate(data[:5]):
            nama = item.get('nama_produk', '')[:40]
            status = item.get('status', '')
            print(f"  {i+1}. {nama}... -> '{status}'")

    else:
        print(f"❌ API failed: {result.get('error', 'Unknown error')}")

if __name__ == '__main__':
    main()

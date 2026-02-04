"""
Service untuk integrasi dengan Fastprint API.
Endpoint: https://recruitment.fastprint.co.id/tes/api_tes_programmer
"""
import os
import hashlib
from datetime import datetime
import requests
from django.db import transaction
from inventory.models import Kategori, Status, Produk


API_ENDPOINT = 'https://recruitment.fastprint.co.id/tes/api_tes_programmer'


def get_md5_password():
    """
    Generate password MD5 dari format: bisacoding-tanggal-bulan-tahun
    Contoh: bisacoding-5-2-26
    """
    now = datetime.now()  # Use local time
    day = now.day
    month = now.month
    year = now.year % 100  # Last two digits
    password_plain = f"bisacoding-{day}-{month}-{year}"
    return hashlib.md5(password_plain.encode()).hexdigest()


def get_plain_password():
    """
    Generate password plain text dari format: bisacoding-tanggal-bulan-tahun
    Contoh: bisacoding-5-2-26
    """
    now = datetime.now()  # Use local time
    day = now.day
    month = now.month
    year = now.year % 100  # Last two digits
    return f"bisacoding-{day}-{month}-{year}"


def get_dynamic_username():
    """
    Generate username sesuai format: tesprogrammer + tanggal + bulan + tahun + C01
    Contoh: tesprogrammer050226C01
    """
    now = datetime.now()  # Use local time
    day = f"{now.day:02d}"
    month = f"{now.month:02d}"
    year = f"{now.year % 100:02d}"
    return f"tesprogrammer{day}{month}{year}C01"


def fetch_products_from_api():
    """
    Fetch data produk dari Fastprint API.
    Returns: dict dengan data atau error.
    """
    username = os.getenv('FASTPRINT_USERNAME', get_dynamic_username())
    password = os.getenv('FASTPRINT_PASSWORD_MD5', get_plain_password())

    session = requests.Session()

    try:
        # Warm-up GET untuk mendapatkan cookies
        session.get('https://recruitment.fastprint.co.id/', timeout=20)

        headers = {
            'Accept': 'application/json, text/plain, */*',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Origin': 'https://recruitment.fastprint.co.id',
            'Referer': 'https://recruitment.fastprint.co.id/',
            'X-Requested-With': 'XMLHttpRequest',
        }

        # Request ke API dengan POST
        response = session.post(
            API_ENDPOINT,
            data={
                'username': username.strip(),
                'password': password.strip(),
            },
            headers=headers,
            timeout=30
        )
        response.raise_for_status()

        data = response.json()
        return {'success': True, 'data': data}

    except requests.exceptions.Timeout:
        return {'success': False, 'error': 'Request timeout'}
    except requests.exceptions.RequestException as e:
        return {'success': False, 'error': f'Request error: {str(e)}'}
    except ValueError as e:
        return {'success': False, 'error': f'Invalid JSON response: {str(e)}'}


def sync_products_from_api():
    """
    Sync produk dari API ke database (idempotent/upsert).
    Returns: dict dengan hasil sync.
    """
    result = fetch_products_from_api()
    
    if not result['success']:
        return result
    
    data = result['data']
    
    # Handle berbagai kemungkinan struktur response
    products = []
    if isinstance(data, list):
        products = data
    elif isinstance(data, dict):
        # Coba ambil dari key yang umum
        products = data.get('data', data.get('produk', data.get('items', [])))

    if not products:
        return {'success': False, 'error': 'No produk found in response'}

    created_count = 0
    updated_count = 0

    try:
        with transaction.atomic():
            for item in products:
                # Ekstrak data dengan fallback
                id_produk = item.get('id_produk') or item.get('id')
                nama_produk = item.get('nama_produk') or item.get('nama') or item.get('name', '')
                harga = item.get('harga') or item.get('price', 0)

                # Additional fields
                brand = item.get('brand', '')
                color = item.get('color', '')
                stock = item.get('stock', 0)
                image_url = item.get('image_url', '')

                # Kategori
                id_kategori = item.get('id_kategori') or item.get('kategori_id', 1)
                nama_kategori = item.get('nama_kategori') or item.get('kategori', 'Uncategorized')

                # Status
                id_status = item.get('id_status') or item.get('status_id', 1)
                nama_status = item.get('nama_status') or item.get('status', 'Unknown')
                
                if not id_produk:
                    continue
                
                # Upsert Kategori
                kategori, _ = Kategori.objects.update_or_create(
                    id_kategori=id_kategori,
                    defaults={'nama_kategori': nama_kategori}
                )
                
                # Upsert Status
                status, _ = Status.objects.update_or_create(
                    id_status=id_status,
                    defaults={'nama_status': nama_status}
                )
                
                # Upsert Produk
                produk, created = Produk.objects.update_or_create(
                    id_produk=id_produk,
                    defaults={
                        'nama_produk': nama_produk,
                        'harga': int(harga) if harga else 0,
                        'brand': brand,
                        'color': color,
                        'stock': int(stock) if stock else 0,
                        'image_url': image_url,
                        'kategori': kategori,
                        'status': status,
                    }
                )
                
                if created:
                    created_count += 1
                else:
                    updated_count += 1
        
        return {
            'success': True,
            'created': created_count,
            'updated': updated_count,
            'total': created_count + updated_count,
        }
        
    except Exception as e:
        return {'success': False, 'error': f'Database error: {str(e)}'}

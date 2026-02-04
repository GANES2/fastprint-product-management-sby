"""
Management command untuk sync data dari Fastprint API.
Usage: python manage.py sync_fastprint [--debug]
"""
import hashlib
from datetime import datetime
from email.utils import parsedate_to_datetime

import pytz
import requests
from django.core.management.base import BaseCommand
from django.db import transaction
from inventory.models import Kategori, Status, Produk


API_URL = "https://recruitment.fastprint.co.id/tes/api_tes_programmer"


def md5(s: str) -> str:
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def build_username(d: int, m: int, yy2: str, suffix: str, pad: bool) -> str:
    # tesprogrammerDDMMYYC01
    if pad:
        return f"tesprogrammer{d:02d}{m:02d}{yy2}{suffix}"
    return f"tesprogrammer{d}{m}{yy2}{suffix}"


def build_password_raw(d: int, m: int, year2: str, year4: str, pad: bool, use_year4: bool) -> str:
    # bisacoding-tgl-bulan-tahun
    dd = f"{d:02d}" if pad else str(d)
    mm = f"{m:02d}" if pad else str(m)
    yy = year4 if use_year4 else year2
    return f"bisacoding-{dd}-{mm}-{yy}"


class Command(BaseCommand):
    help = "Sync produk dari Fastprint API"

    def add_arguments(self, parser):
        parser.add_argument("--debug", action="store_true", help="Print debug")

    def handle(self, *args, **opts):
        self.stdout.write("----------------------------------------")
        self.stdout.write("Memulai sync dari Fastprint API...")
        self.stdout.write("----------------------------------------")

        s = requests.Session()
        headers = {
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json, text/plain, */*",
            "Referer": API_URL,
            "Origin": "https://recruitment.fastprint.co.id",
        }

        try:
            # 1) GET dulu (ambil Date + cookie)
            r0 = s.get(API_URL, headers=headers, timeout=20)
            date_hdr = r0.headers.get("Date")
            if not date_hdr:
                raise RuntimeError("Header Date tidak ada. Coba ulang.")

            dt_gmt = parsedate_to_datetime(date_hdr)
            wib = pytz.timezone("Asia/Jakarta")
            dt = dt_gmt.astimezone(wib)

            d, m = dt.day, dt.month
            year4 = dt.strftime("%Y")   # 2026
            year2 = dt.strftime("%y")   # 26

            # 2) Coba semua kombinasi umum yang sering "nge-prank"
            suffixes = ["C01", "C02", "C03", "C04", "C05"]
            pads = [True, False]        # 05 vs 5
            year_modes = [False, True]  # 2 digit vs 4 digit

            last_text = ""
            for suffix in suffixes:
                for pad in pads:
                    # username selalu pakai year2 (pattern resmi), tapi kita juga coba pad/no-pad
                    username = build_username(d, m, year2, suffix, pad)

                    for use_year4 in year_modes:
                        raw = build_password_raw(d, m, year2, year4, pad, use_year4)
                        password_md5 = md5(raw)

                        # beberapa server maunya form (data=), beberapa maunya json (json=)
                        # kita coba dua-duanya
                        for mode in ("data", "json"):
                            payload = {"username": username, "password": password_md5}
                            if mode == "data":
                                r = s.post(API_URL, data=payload, headers=headers, timeout=20)
                            else:
                                r = s.post(API_URL, json=payload, headers=headers, timeout=20)

                            if opts["debug"]:
                                self.stdout.write(
                                    f"[TRY] u={username} raw={raw} md5={password_md5} mode={mode} => {r.status_code}"
                                )

                            last_text = r.text
                            if r.status_code == 200:
                                try:
                                    response_data = r.json()
                                    if response_data.get('error') == 0 and 'data' in response_data:
                                        data = response_data['data']
                                        if isinstance(data, list):
                                            self.stdout.write(f"✅ Auth OK. Dapat {len(data)} item.")
                                        else:
                                            self.stdout.write(f"✅ Auth OK. Data field is not a list: {type(data)}")
                                            continue
                                    else:
                                        self.stdout.write(f"✅ Auth OK. Unexpected response structure: {response_data}")
                                        continue
                                except ValueError:
                                    self.stdout.write(f"✅ Auth OK. Response text: {r.text[:200]}...")
                                    continue  # Skip if not JSON

                                # Simpan ke DB
                                created_count = 0
                                updated_count = 0

                                try:
                                    with transaction.atomic():
                                        for item in data:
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

                                            # Status - map "bisa dijual" to ID 2, others to ID 1
                                            status_text = item.get('status', '').strip().lower()
                                            if status_text == 'bisa dijual':
                                                id_status = 2
                                                nama_status = 'bisa dijual'
                                            else:
                                                id_status = 1
                                                nama_status = 'tidak bisa dijual'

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

                                    self.stdout.write(self.style.SUCCESS("Sync berhasil!"))
                                    self.stdout.write(f"  - Produk baru    : {created_count}")
                                    self.stdout.write(f"  - Produk diupdate: {updated_count}")
                                    self.stdout.write(f"  - Total          : {created_count + updated_count}")
                                    self.stdout.write("----------------------------------------")
                                    self.stdout.write("Sync selesai ✅")
                                    return

                                except Exception as e:
                                    self.stdout.write(self.style.ERROR(f"Sync gagal saat simpan DB: {e}"))
                                    self.stdout.write("----------------------------------------")
                                    return

            # kalau semua gagal
            self.stdout.write("❌ Semua kombinasi kredensial gagal.")
            self.stdout.write("Potongan response server:")
            self.stdout.write(last_text[:300])
            self.stdout.write("----------------------------------------")

        except requests.HTTPError as e:
            self.stdout.write(f"Sync gagal: Request error: {e}")
            self.stdout.write("----------------------------------------")
        except Exception as e:
            self.stdout.write(f"Sync gagal: {e}")
            self.stdout.write("----------------------------------------")

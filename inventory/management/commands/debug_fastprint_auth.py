from django.core.management.base import BaseCommand
import hashlib
from datetime import datetime, timedelta
import os
import requests

URL = "https://recruitment.fastprint.co.id/tes/api_tes_programmer"

class Command(BaseCommand):
    help = "Debug auth Fastprint: coba password hari ini/kemarin/besok + print response."

    def handle(self, *args, **options):
        username = os.getenv("FASTPRINT_USERNAME", "").strip()
        if not username:
            self.stdout.write(self.style.ERROR("FASTPRINT_USERNAME belum diset di ENV"))
            return

        candidates = []
        for d in [-1, 0, 1]:
            dt = datetime.now() + timedelta(days=d)
            plain = f"bisacoding-{dt.day}-{dt.month}-{str(dt.year)[-2:]}"
            md5 = hashlib.md5(plain.encode()).hexdigest()
            candidates.append((plain, md5))

        s = requests.Session()
        s.get("https://recruitment.fastprint.co.id/", timeout=20)

        headers = {
            "Accept": "application/json, text/plain, */*",
            "User-Agent": "Mozilla/5.0",
            "Origin": "https://recruitment.fastprint.co.id",
            "Referer": "https://recruitment.fastprint.co.id/",
            "X-Requested-With": "XMLHttpRequest",
        }

        for plain, md5 in candidates:
            payload = {"username": username, "password": md5}
            r = s.post(URL, data=payload, headers=headers, timeout=30)
            self.stdout.write("\n----------------------------------------")
            self.stdout.write(f"TRY PLAIN: {plain}")
            self.stdout.write(f"MD5     : {md5}")
            self.stdout.write(f"STATUS  : {r.status_code}")
            self.stdout.write(f"TEXT    : {r.text[:300]}")
            self.stdout.write(f"SET-COOKIE: {r.headers.get('Set-Cookie')}")
            self.stdout.write(f"COOKIES   : {s.cookies.get_dict()}")
            if r.ok:
                self.stdout.write(self.style.SUCCESS("SUCCESS ✅ (auth accepted)"))
                break
            else:
                self.stdout.write(self.style.WARNING("FAILED ❌"))

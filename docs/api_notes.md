# Fastprint API Integration Notes

## API Endpoint
- URL: `https://recruitment.fastprint.co.id/tes/api_tes_programmer`
- Method: POST
- Content-Type: application/x-www-form-urlencoded

## Authentication
- Username: `tesprogrammer030226C16` (fixed as per task requirement)
- Password: MD5 hash of `bisacoding-3-2-26` = `b6ec2138617c7a4bd366878d30b4ee70`

## Request Headers
```
Accept: application/json, text/plain, */*
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36
Origin: https://recruitment.fastprint.co.id
Referer: https://recruitment.fastprint.co.id/
X-Requested-With: XMLHttpRequest
```

## Session Handling
- Uses `requests.Session()` for cookie persistence
- Warm-up GET request to `https://recruitment.fastprint.co.id/` to obtain cookies
- POST request with credentials to API endpoint

## Response Structure
The API returns a JSON array of product objects with the following structure:
```json
[
  {
    "id_produk": 1,
    "nama_produk": "Product Name",
    "harga": 100000,
    "id_kategori": 1,
    "nama_kategori": "Category Name",
    "id_status": 1,
    "nama_status": "bisa dijual"
  }
]
```

## Sync Process
1. Fetch data from API
2. Parse JSON response
3. Upsert categories, statuses, and products to database
4. Handle foreign key relationships
5. Return sync statistics (created/updated counts)

## Error Handling
- Timeout: 30 seconds for API requests
- Invalid credentials: 400 Bad Request
- Network errors: Connection timeouts, DNS failures
- JSON parsing errors: Invalid response format

## Testing
Use the management command for testing:
```bash
python manage.py sync_fastprint
```

Expected output on success:
```
Memulai sync dari Fastprint API...
----------------------------------------
Sync berhasil!
  - Produk baru    : 30
  - Produk diupdate: 0
  - Total          : 30
----------------------------------------

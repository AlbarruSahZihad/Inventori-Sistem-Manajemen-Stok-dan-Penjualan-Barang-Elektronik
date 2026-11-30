# Sistem Manajemen Stok dan Penjualan Barang Elektronik
PT Maju Jaya Elektronik - Python OOP + Flask + SQLite

## Menjalankan
    pip install -r requirements.txt
    python app.py
Buka http://127.0.0.1:5000

## Akun awal
| Username | Password  | Peran |
|----------|-----------|-------|
| admin    | admin123  | Admin |
| kasir    | kasir123  | Kasir |

Ganti password akun bawaan dan atur variabel lingkungan SECRET_KEY sebelum dipakai sungguhan.

## Struktur
- models/    : kelas OOP (Barang, Laptop, HP, Aksesori, Admin, Kasir)
- services/  : logika bisnis dan akses database
- routes/    : penghubung halaman web dengan logika
- templates/ : tampilan HTML (Bootstrap)

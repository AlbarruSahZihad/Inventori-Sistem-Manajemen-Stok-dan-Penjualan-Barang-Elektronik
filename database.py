import os
import sqlite3
from flask import g

DB_PATH = os.environ.get("INVENTORI_DB", "inventori.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS pengguna (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    peran TEXT NOT NULL CHECK (peran IN ('admin', 'kasir'))
);
CREATE TABLE IF NOT EXISTS barang (
    kode TEXT PRIMARY KEY,
    nama TEXT NOT NULL,
    jenis TEXT NOT NULL,
    harga INTEGER NOT NULL,
    stok INTEGER NOT NULL,
    stok_min INTEGER NOT NULL DEFAULT 5,
    ram INTEGER,
    memori INTEGER
);
CREATE TABLE IF NOT EXISTS transaksi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    waktu TEXT NOT NULL,
    kasir_id INTEGER NOT NULL,
    pelanggan TEXT,
    total INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS item_transaksi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaksi_id INTEGER NOT NULL,
    kode_barang TEXT NOT NULL,
    jumlah INTEGER NOT NULL,
    harga_satuan INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS riwayat_stok (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    waktu TEXT NOT NULL,
    kode_barang TEXT NOT NULL,
    jenis_perubahan TEXT NOT NULL,
    jumlah INTEGER NOT NULL,
    stok_akhir INTEGER NOT NULL,
    user_id INTEGER,
    keterangan TEXT
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript(SCHEMA)
    db.commit()

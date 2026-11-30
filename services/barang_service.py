from datetime import datetime
from database import get_db
from models.barang import BarangFactory


class BarangRepository:
    """Akses data barang + pencatatan riwayat stok."""

    def cari(self, kode):
        row = get_db().execute("SELECT * FROM barang WHERE kode = ?", (kode,)).fetchone()
        return BarangFactory.dari_row(row) if row else None

    def semua(self, jenis="", kata=""):
        sql = "SELECT * FROM barang WHERE (nama LIKE ? OR kode LIKE ?)"
        par = [f"%{kata}%", f"%{kata}%"]
        if jenis:
            sql += " AND jenis = ?"
            par.append(jenis)
        rows = get_db().execute(sql + " ORDER BY nama", par).fetchall()
        return [BarangFactory.dari_row(r) for r in rows]

    def menipis(self):
        return [b for b in self.semua() if b.status() != "aman"]

    def simpan(self, b, user_id=None):
        db = get_db()
        if self.cari(b.kode):
            raise ValueError(f"Kode {b.kode} sudah digunakan")
        d = b.data_khusus()
        try:
            db.execute(
                "INSERT INTO barang (kode, nama, jenis, harga, stok, stok_min, ram, memori) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (b.kode, b.nama, b.JENIS, b.harga, b.stok, b.stok_min,
                 d.get("ram"), d.get("memori")),
            )
            if b.stok > 0:
                self.catat_riwayat(b.kode, "masuk", b.stok, b.stok, user_id, "Stok awal")
            db.commit()
        except Exception:
            db.rollback()
            raise

    def ubah(self, kode, nama, harga, stok_min, ram=0, memori=0):
        lama = self.cari(kode)
        if lama is None:
            raise ValueError(f"Barang dengan kode {kode} tidak ditemukan")
        # buat objek baru agar semua aturan validasi ikut dijalankan
        baru = BarangFactory.buat(lama.JENIS, kode, nama, harga, lama.stok, stok_min, ram, memori)
        d = baru.data_khusus()
        db = get_db()
        db.execute(
            "UPDATE barang SET nama=?, harga=?, stok_min=?, ram=?, memori=? WHERE kode=?",
            (baru.nama, baru.harga, baru.stok_min, d.get("ram"), d.get("memori"), kode),
        )
        db.commit()

    def hapus(self, kode):
        db = get_db()
        dipakai = db.execute("SELECT COUNT(*) FROM item_transaksi WHERE kode_barang = ?",
                             (kode,)).fetchone()[0]
        if dipakai:
            raise ValueError("Barang sudah pernah terjual dan tidak bisa dihapus")
        db.execute("DELETE FROM barang WHERE kode = ?", (kode,))
        db.commit()

    # --- dipakai juga oleh PenjualanService (tanpa commit sendiri) ---
    def update_stok(self, b):
        get_db().execute("UPDATE barang SET stok = ? WHERE kode = ?", (b.stok, b.kode))

    def catat_riwayat(self, kode, jenis, jumlah, stok_akhir, user_id, ket=""):
        get_db().execute(
            "INSERT INTO riwayat_stok (waktu, kode_barang, jenis_perubahan, jumlah, "
            "stok_akhir, user_id, keterangan) VALUES (?,?,?,?,?,?,?)",
            (datetime.now().isoformat(timespec="seconds"), kode, jenis, jumlah,
             stok_akhir, user_id, ket),
        )

    def tambah_stok(self, kode, jumlah, user_id, ket=""):
        b = self.cari(kode)
        if b is None:
            raise ValueError(f"Barang dengan kode {kode} tidak ditemukan")
        b.tambah_stok(jumlah)
        db = get_db()
        try:
            self.update_stok(b)
            self.catat_riwayat(kode, "masuk", jumlah, b.stok, user_id, ket)
            db.commit()
        except Exception:
            db.rollback()
            raise
        return b

    def sesuaikan_stok(self, kode, stok_fisik, user_id, alasan):
        b = self.cari(kode)
        if b is None:
            raise ValueError(f"Barang dengan kode {kode} tidak ditemukan")
        if not alasan.strip():
            raise ValueError("Alasan penyesuaian wajib diisi")
        selisih = stok_fisik - b.stok
        if selisih == 0:
            raise ValueError("Stok fisik sama dengan stok sistem, tidak ada yang perlu disesuaikan")
        b.atur_stok(stok_fisik)
        db = get_db()
        try:
            self.update_stok(b)
            self.catat_riwayat(kode, "penyesuaian", selisih, b.stok, user_id, alasan.strip())
            db.commit()
        except Exception:
            db.rollback()
            raise
        return selisih

    def riwayat(self, kode="", limit=200):
        sql = ("SELECT r.*, b.nama, p.username FROM riwayat_stok r "
               "LEFT JOIN barang b ON b.kode = r.kode_barang "
               "LEFT JOIN pengguna p ON p.id = r.user_id ")
        par = []
        if kode:
            sql += "WHERE r.kode_barang = ? "
            par.append(kode)
        sql += "ORDER BY r.id DESC LIMIT ?"
        par.append(limit)
        return get_db().execute(sql, par).fetchall()

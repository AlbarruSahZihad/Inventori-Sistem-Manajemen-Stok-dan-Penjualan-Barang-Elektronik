from datetime import datetime
from database import get_db
from services.barang_service import BarangRepository


class PenjualanService:
    def __init__(self):
        self.repo = BarangRepository()

    def proses(self, keranjang, kasir_id, pelanggan=""):
        """keranjang: list (kode, jumlah). Mengembalikan id transaksi."""
        if not keranjang:
            raise ValueError("Keranjang masih kosong")

        gabung = {}                      # gabungkan kode yang sama
        for kode, jumlah in keranjang:
            gabung[kode] = gabung.get(kode, 0) + jumlah

        db = get_db()
        try:
            item, total = [], 0
            for kode, jumlah in gabung.items():
                barang = self.repo.cari(kode)
                if barang is None:
                    raise ValueError(f"Barang dengan kode {kode} tidak ditemukan")
                barang.kurangi_stok(jumlah)          # validasi ada di dalam kelas
                item.append((barang, jumlah))
                total += barang.harga * jumlah

            waktu = datetime.now().isoformat(timespec="seconds")
            cur = db.execute(
                "INSERT INTO transaksi (waktu, kasir_id, pelanggan, total) VALUES (?,?,?,?)",
                (waktu, kasir_id, pelanggan.strip(), total),
            )
            trx_id = cur.lastrowid
            for barang, jumlah in item:
                db.execute(
                    "INSERT INTO item_transaksi (transaksi_id, kode_barang, jumlah, harga_satuan) "
                    "VALUES (?,?,?,?)", (trx_id, barang.kode, jumlah, barang.harga),
                )
                self.repo.update_stok(barang)
                self.repo.catat_riwayat(barang.kode, "terjual", -jumlah, barang.stok,
                                        kasir_id, f"Transaksi #{trx_id}")
            db.commit()                              # semua berhasil -> simpan
            return trx_id
        except Exception:
            db.rollback()                            # ada yang gagal -> batalkan semua
            raise

    def detail(self, trx_id):
        db = get_db()
        t = db.execute(
            "SELECT t.*, p.username AS kasir FROM transaksi t "
            "LEFT JOIN pengguna p ON p.id = t.kasir_id WHERE t.id = ?", (trx_id,)
        ).fetchone()
        if t is None:
            return None, []
        items = db.execute(
            "SELECT i.*, b.nama, i.jumlah * i.harga_satuan AS subtotal "
            "FROM item_transaksi i LEFT JOIN barang b ON b.kode = i.kode_barang "
            "WHERE i.transaksi_id = ?", (trx_id,)
        ).fetchall()
        return t, items

    def baris_laporan(self, dari, sampai, kasir_id=None):
        sql = (
            "SELECT t.id AS trx, t.waktu, p.username AS kasir, i.kode_barang, b.nama, "
            "i.jumlah, i.harga_satuan, i.jumlah * i.harga_satuan AS subtotal "
            "FROM item_transaksi i "
            "JOIN transaksi t ON t.id = i.transaksi_id "
            "LEFT JOIN barang b ON b.kode = i.kode_barang "
            "LEFT JOIN pengguna p ON p.id = t.kasir_id "
            "WHERE substr(t.waktu, 1, 10) BETWEEN ? AND ? "
        )
        par = [dari, sampai]
        if kasir_id is not None:
            sql += "AND t.kasir_id = ? "
            par.append(kasir_id)
        sql += "ORDER BY t.id DESC, i.id"
        return get_db().execute(sql, par).fetchall()

from datetime import date, timedelta
from database import get_db


class LaporanService:
    def ringkasan(self):
        db = get_db()
        hari_ini = date.today().isoformat()
        jenis = db.execute("SELECT COUNT(*) FROM barang").fetchone()[0]
        nilai = db.execute("SELECT COALESCE(SUM(harga * stok), 0) FROM barang").fetchone()[0]
        habis = db.execute("SELECT COUNT(*) FROM barang WHERE stok = 0").fetchone()[0]
        menipis = db.execute(
            "SELECT COUNT(*) FROM barang WHERE stok > 0 AND stok <= stok_min").fetchone()[0]
        omzet, jumlah_trx = db.execute(
            "SELECT COALESCE(SUM(total), 0), COUNT(*) FROM transaksi "
            "WHERE substr(waktu, 1, 10) = ?", (hari_ini,)).fetchone()
        return {"jenis": jenis, "nilai_stok": nilai, "habis": habis, "menipis": menipis,
                "omzet_hari_ini": omzet, "transaksi_hari_ini": jumlah_trx}

    def grafik_7_hari(self):
        awal = date.today() - timedelta(days=6)
        rows = get_db().execute(
            "SELECT substr(waktu, 1, 10) AS tgl, SUM(total) AS total FROM transaksi "
            "WHERE substr(waktu, 1, 10) >= ? GROUP BY tgl", (awal.isoformat(),)).fetchall()
        data = {r["tgl"]: r["total"] for r in rows}
        label, nilai = [], []
        for i in range(7):
            d = awal + timedelta(days=i)
            label.append(d.strftime("%d/%m"))
            nilai.append(data.get(d.isoformat(), 0))
        return label, nilai

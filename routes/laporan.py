import csv
import io
from datetime import date, datetime
from flask import Blueprint, render_template, request, Response
from routes.auth import akses, pengguna_saat_ini
from services.barang_service import BarangRepository
from services.laporan_service import LaporanService
from services.penjualan_service import PenjualanService

bp = Blueprint("laporan", __name__)
barang_repo = BarangRepository()
laporan = LaporanService()
penjualan_service = PenjualanService()


def _tanggal(teks, default):
    try:
        return datetime.strptime(teks, "%Y-%m-%d").date().isoformat()
    except (ValueError, TypeError):
        return default


def _ambil_baris():
    hari_ini = date.today()
    dari = _tanggal(request.args.get("dari"), hari_ini.replace(day=1).isoformat())
    sampai = _tanggal(request.args.get("sampai"), hari_ini.isoformat())
    p = pengguna_saat_ini()
    kasir_id = None if p.boleh("riwayat_semua") else p.id    # kasir hanya melihat miliknya
    return dari, sampai, penjualan_service.baris_laporan(dari, sampai, kasir_id)


@bp.route("/dashboard")
@akses()
def dashboard():
    label, nilai = laporan.grafik_7_hari()
    return render_template("dashboard.html", r=laporan.ringkasan(),
                           menipis=barang_repo.menipis(), label=label, nilai=nilai)


@bp.route("/laporan/penjualan")
@akses("lihat_penjualan")
def penjualan():
    dari, sampai, baris = _ambil_baris()
    total = sum(b["subtotal"] for b in baris)
    return render_template("laporan_penjualan.html", baris=baris, total=total,
                           dari=dari, sampai=sampai)


@bp.route("/laporan/penjualan.csv")
@akses("lihat_penjualan")
def penjualan_csv():
    dari, sampai, baris = _ambil_baris()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["No Transaksi", "Waktu", "Kasir", "Kode", "Barang", "Jumlah", "Harga Satuan", "Subtotal"])
    for b in baris:
        w.writerow([b["trx"], b["waktu"].replace("T", " "), b["kasir"], b["kode_barang"],
                    b["nama"], b["jumlah"], b["harga_satuan"], b["subtotal"]])
    w.writerow(["", "", "", "", "", "", "TOTAL PENDAPATAN", sum(b["subtotal"] for b in baris)])
    return Response("\ufeff" + buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=penjualan_{dari}_{sampai}.csv"})

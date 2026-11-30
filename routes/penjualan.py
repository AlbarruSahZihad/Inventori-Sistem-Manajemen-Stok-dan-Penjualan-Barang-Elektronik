from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from routes.auth import akses, pengguna_saat_ini
from services.barang_service import BarangRepository
from services.penjualan_service import PenjualanService
from utils import ke_int

bp = Blueprint("penjualan", __name__, url_prefix="/penjualan")
repo = BarangRepository()
service = PenjualanService()


@bp.route("/")
@akses("jual")
def halaman():
    q = request.args.get("q", "").strip()
    baris, total = [], 0
    for kode, jumlah in session.get("keranjang", []):
        b = repo.cari(kode)
        if b is None:
            continue
        baris.append((b, jumlah, b.harga * jumlah))
        total += b.harga * jumlah
    return render_template("penjualan.html", baris=baris, total=total,
                           hasil=repo.semua(kata=q)[:20], q=q)


@bp.route("/tambah", methods=["POST"])
@akses("jual")
def tambah():
    kode = request.form.get("kode", "")
    try:
        jumlah = ke_int(request.form.get("jumlah"), "Jumlah")
        if jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari nol")
        barang = repo.cari(kode)
        if barang is None:
            raise ValueError(f"Barang dengan kode {kode} tidak ditemukan")

        keranjang = session.get("keranjang", [])
        sudah = sum(j for k, j in keranjang if k == kode)
        if sudah + jumlah > barang.stok:
            raise ValueError(f"Stok tidak cukup (sisa {barang.stok}, di keranjang {sudah})")
        keranjang.append([kode, jumlah])
        session["keranjang"] = keranjang
        flash(f"{barang.nama} x{jumlah} masuk keranjang", "success")
    except ValueError as e:
        flash(str(e), "danger")
    return redirect(url_for("penjualan.halaman"))


@bp.route("/hapus/<int:i>", methods=["POST"])
@akses("jual")
def hapus_item(i):
    keranjang = session.get("keranjang", [])
    if 0 <= i < len(keranjang):
        keranjang.pop(i)
        session["keranjang"] = keranjang
    return redirect(url_for("penjualan.halaman"))


@bp.route("/kosongkan", methods=["POST"])
@akses("jual")
def kosongkan():
    session.pop("keranjang", None)
    return redirect(url_for("penjualan.halaman"))


@bp.route("/bayar", methods=["POST"])
@akses("jual")
def bayar():
    try:
        trx_id = service.proses([tuple(x) for x in session.get("keranjang", [])],
                                session["user_id"], request.form.get("pelanggan", ""))
    except ValueError as e:
        flash(str(e), "danger")
        return redirect(url_for("penjualan.halaman"))
    session.pop("keranjang", None)
    return redirect(url_for("penjualan.struk", trx_id=trx_id))


@bp.route("/struk/<int:trx_id>")
@akses("lihat_penjualan")
def struk(trx_id):
    t, items = service.detail(trx_id)
    p = pengguna_saat_ini()
    if t is None or (not p.boleh("riwayat_semua") and t["kasir_id"] != p.id):
        flash("Transaksi tidak ditemukan", "danger")
        return redirect(url_for("laporan.penjualan"))
    return render_template("struk.html", t=t, items=items)

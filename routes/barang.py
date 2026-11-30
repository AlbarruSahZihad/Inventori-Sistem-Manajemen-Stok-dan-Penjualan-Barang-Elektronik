import csv
import io
from flask import (Blueprint, render_template, request, redirect, url_for,
                   session, flash, Response)
from models.barang import BarangFactory
from routes.auth import akses
from services.barang_service import BarangRepository
from utils import ke_int, KODE_RE

bp = Blueprint("barang", __name__, url_prefix="/barang")
repo = BarangRepository()


def _baca_form(f, jenis):
    return {
        "nama": f.get("nama", "").strip(),
        "harga": ke_int(f.get("harga"), "Harga"),
        "stok_min": ke_int(f.get("stok_min", 5), "Stok minimum"),
        "ram": ke_int(f.get("ram") or 0, "RAM") if jenis == "Laptop" else 0,
        "memori": ke_int(f.get("memori") or 0, "Memori") if jenis == "HP" else 0,
    }


@bp.route("/")
@akses("cek_stok")
def daftar():
    jenis = request.args.get("jenis", "")
    q = request.args.get("q", "").strip()
    return render_template("barang_list.html", daftar=repo.semua(jenis, q), jenis=jenis, q=q)


@bp.route("/tambah", methods=["GET", "POST"])
@akses("kelola_barang")
def tambah():
    if request.method == "POST":
        f = request.form
        try:
            jenis = f.get("jenis", "")
            kode = f.get("kode", "").strip()
            if not KODE_RE.match(kode):
                raise ValueError("Kode hanya boleh berisi huruf, angka, tanda - dan _")
            stok = ke_int(f.get("stok"), "Stok awal")
            d = _baca_form(f, jenis)
            b = BarangFactory.buat(jenis, kode, d["nama"], d["harga"], stok,
                                   d["stok_min"], d["ram"], d["memori"])
            repo.simpan(b, session["user_id"])
            flash(f"Barang {b.nama} berhasil ditambahkan", "success")
            return redirect(url_for("barang.daftar"))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template("barang_form.html", mode="tambah", b=None, data=request.form)


@bp.route("/<kode>/ubah", methods=["GET", "POST"])
@akses("kelola_barang")
def ubah(kode):
    b = repo.cari(kode)
    if b is None:
        flash(f"Barang dengan kode {kode} tidak ditemukan", "danger")
        return redirect(url_for("barang.daftar"))
    if request.method == "POST":
        try:
            d = _baca_form(request.form, b.JENIS)
            repo.ubah(kode, d["nama"], d["harga"], d["stok_min"], d["ram"], d["memori"])
            flash("Data barang berhasil diperbarui", "success")
            return redirect(url_for("barang.daftar"))
        except ValueError as e:
            flash(str(e), "danger")
        data = request.form
    else:
        data = {"nama": b.nama, "harga": b.harga, "stok_min": b.stok_min,
                "ram": getattr(b, "ram", ""), "memori": getattr(b, "memori", "")}
    return render_template("barang_form.html", mode="ubah", b=b, data=data)


@bp.route("/<kode>/hapus", methods=["POST"])
@akses("kelola_barang")
def hapus(kode):
    try:
        repo.hapus(kode)
        flash("Barang berhasil dihapus", "success")
    except ValueError as e:
        flash(str(e), "danger")
    return redirect(url_for("barang.daftar"))


@bp.route("/stok")
@akses("kelola_stok")
def stok():
    return render_template("stok.html", semua=repo.semua(), kode_terpilih=request.args.get("kode", ""))


@bp.route("/stok/masuk", methods=["POST"])
@akses("kelola_stok")
def stok_masuk():
    try:
        b = repo.tambah_stok(request.form.get("kode", ""),
                             ke_int(request.form.get("jumlah"), "Jumlah"),
                             session["user_id"], request.form.get("keterangan", "").strip())
        flash(f"Stok {b.nama} bertambah, sekarang {b.stok}", "success")
    except ValueError as e:
        flash(str(e), "danger")
    return redirect(url_for("barang.stok"))


@bp.route("/stok/sesuaikan", methods=["POST"])
@akses("kelola_stok")
def stok_sesuaikan():
    try:
        selisih = repo.sesuaikan_stok(request.form.get("kode", ""),
                                      ke_int(request.form.get("stok_fisik"), "Stok fisik"),
                                      session["user_id"], request.form.get("alasan", ""))
        flash(f"Stok disesuaikan (selisih {selisih:+d})", "success")
    except ValueError as e:
        flash(str(e), "danger")
    return redirect(url_for("barang.stok"))


@bp.route("/riwayat")
@akses("riwayat_stok")
def riwayat():
    kode = request.args.get("kode", "").strip()
    return render_template("riwayat_stok.html", baris=repo.riwayat(kode), kode=kode)


@bp.route("/export.csv")
@akses("laporan_stok")
def export_csv():
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Kode", "Nama", "Jenis", "Keterangan", "Harga", "Stok", "Stok Minimum", "Status", "Nilai Stok"])
    for b in repo.semua():
        w.writerow([b.kode, b.nama, b.JENIS, b.get_keterangan(), b.harga, b.stok,
                    b.stok_min, b.status(), b.nilai_stok()])
    return Response("\ufeff" + buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=laporan_stok.csv"})

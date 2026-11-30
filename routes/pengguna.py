from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from routes.auth import akses
from services.pengguna_service import PenggunaRepository

bp = Blueprint("pengguna", __name__, url_prefix="/pengguna")
repo = PenggunaRepository()


@bp.route("/")
@akses("kelola_pengguna")
def daftar():
    return render_template("pengguna.html", daftar=repo.semua())


@bp.route("/tambah", methods=["POST"])
@akses("kelola_pengguna")
def tambah():
    try:
        repo.tambah(request.form.get("username", ""), request.form.get("password", ""),
                    request.form.get("peran", ""))
        flash("Pengguna berhasil ditambahkan", "success")
    except ValueError as e:
        flash(str(e), "danger")
    return redirect(url_for("pengguna.daftar"))


@bp.route("/<int:user_id>/hapus", methods=["POST"])
@akses("kelola_pengguna")
def hapus(user_id):
    if user_id == session["user_id"]:
        flash("Anda tidak bisa menghapus akun yang sedang dipakai", "danger")
    else:
        try:
            repo.hapus(user_id)
            flash("Pengguna berhasil dihapus", "success")
        except ValueError as e:
            flash(str(e), "danger")
    return redirect(url_for("pengguna.daftar"))

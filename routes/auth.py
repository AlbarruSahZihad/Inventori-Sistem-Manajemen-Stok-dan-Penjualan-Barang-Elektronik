from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.pengguna import PenggunaFactory
from services.pengguna_service import PenggunaRepository

bp = Blueprint("auth", __name__)
repo = PenggunaRepository()


def pengguna_saat_ini():
    """Objek Admin/Kasir dari session, atau None bila belum login."""
    if "user_id" not in session:
        return None
    return PenggunaFactory.buat(session["peran"], session["user_id"], session["username"])


def akses(izin=None):
    """Decorator: wajib login, dan (opsional) wajib punya izin tertentu."""
    def dekorator(f):
        @wraps(f)
        def bungkus(*a, **kw):
            p = pengguna_saat_ini()
            if p is None:
                return redirect(url_for("auth.login"))
            if izin and not p.boleh(izin):
                flash("Anda tidak memiliki akses ke halaman tersebut", "danger")
                return redirect(url_for("laporan.dashboard"))
            return f(*a, **kw)
        return bungkus
    return dekorator


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = repo.verifikasi(request.form.get("username", "").strip(),
                            request.form.get("password", ""))
        if u:
            session.clear()
            session.update(user_id=u["id"], username=u["username"], peran=u["peran"])
            return redirect(url_for("laporan.dashboard"))
        flash("Username atau password salah", "danger")
    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))

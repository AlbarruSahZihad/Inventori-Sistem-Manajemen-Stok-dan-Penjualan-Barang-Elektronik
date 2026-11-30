import os
from flask import Flask, redirect, url_for
from database import close_db, init_db, get_db
from models.barang import BarangFactory
from routes import auth, barang, penjualan, laporan, pengguna
from services.barang_service import BarangRepository
from services.pengguna_service import PenggunaRepository
from utils import rupiah, tgl


def siapkan_data_awal():
    """Isi akun dan contoh barang saat database masih kosong."""
    db = get_db()
    users = PenggunaRepository()
    if not db.execute("SELECT 1 FROM pengguna LIMIT 1").fetchone():
        users.tambah("admin", "admin123", "admin")
        users.tambah("kasir", "kasir123", "kasir")

    if not db.execute("SELECT 1 FROM barang LIMIT 1").fetchone():
        repo = BarangRepository()
        contoh = [
            BarangFactory.buat("Laptop", "LPT-001", "Asus Vivobook 14", 7500000, 10, 3, ram=8),
            BarangFactory.buat("Laptop", "LPT-002", "Lenovo ThinkPad E14", 11200000, 4, 3, ram=16),
            BarangFactory.buat("HP", "HP-001", "Samsung Galaxy A55", 5800000, 15, 5, memori=256),
            BarangFactory.buat("HP", "HP-002", "Xiaomi Redmi Note 13", 3200000, 20, 5, memori=128),
            BarangFactory.buat("Aksesori", "AKS-001", "Charger 33W", 120000, 40, 10),
            BarangFactory.buat("Aksesori", "AKS-002", "Earphone Bluetooth", 250000, 8, 10),
        ]
        for b in contoh:
            repo.simpan(b, 1)


def buat_aplikasi():
    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", "ganti-dengan-kunci-rahasia")
    app.teardown_appcontext(close_db)

    for modul in (auth, barang, penjualan, laporan, pengguna):
        app.register_blueprint(modul.bp)

    app.jinja_env.filters["rupiah"] = rupiah
    app.jinja_env.filters["tgl"] = tgl

    @app.context_processor
    def sisipkan_pengguna():
        return {"pengguna": auth.pengguna_saat_ini()}

    @app.route("/")
    def index():
        return redirect(url_for("laporan.dashboard"))

    with app.app_context():
        init_db()
        siapkan_data_awal()
    return app


if __name__ == "__main__":
    buat_aplikasi().run(debug=True)

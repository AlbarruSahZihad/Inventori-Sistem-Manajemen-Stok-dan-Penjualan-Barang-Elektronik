import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db


class PenggunaRepository:
    def cari_username(self, username):
        return get_db().execute("SELECT * FROM pengguna WHERE username = ?",
                                (username,)).fetchone()

    def verifikasi(self, username, password):
        row = self.cari_username(username)
        if row and check_password_hash(row["password_hash"], password):
            return row
        return None

    def semua(self):
        return get_db().execute("SELECT id, username, peran FROM pengguna ORDER BY id").fetchall()

    def tambah(self, username, password, peran):
        username = username.strip()
        if not username:
            raise ValueError("Username wajib diisi")
        if len(password) < 6:
            raise ValueError("Password minimal 6 karakter")
        if peran not in ("admin", "kasir"):
            raise ValueError("Peran tidak valid")
        db = get_db()
        try:
            db.execute("INSERT INTO pengguna (username, password_hash, peran) VALUES (?,?,?)",
                       (username, generate_password_hash(password), peran))
            db.commit()
        except sqlite3.IntegrityError:
            raise ValueError(f"Username {username} sudah digunakan")

    def hapus(self, user_id):
        db = get_db()
        terpakai = db.execute("SELECT COUNT(*) FROM transaksi WHERE kasir_id = ?",
                              (user_id,)).fetchone()[0]
        if terpakai:
            raise ValueError("Pengguna sudah memiliki transaksi dan tidak bisa dihapus")
        db.execute("DELETE FROM pengguna WHERE id = ?", (user_id,))
        db.commit()

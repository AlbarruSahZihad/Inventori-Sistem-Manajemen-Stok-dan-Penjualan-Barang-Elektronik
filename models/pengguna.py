class Pengguna:
    PERAN = ""

    def __init__(self, id, username):
        self.id = id
        self.username = username

    def hak_akses(self):
        return set()

    def boleh(self, aksi):
        return aksi in self.hak_akses()


class Admin(Pengguna):
    PERAN = "admin"

    def hak_akses(self):
        return {"kelola_barang", "kelola_stok", "riwayat_stok", "laporan_stok",
                "kelola_pengguna", "jual", "cek_stok",
                "lihat_penjualan", "riwayat_semua"}


class Kasir(Pengguna):
    PERAN = "kasir"

    def hak_akses(self):
        return {"jual", "cek_stok", "lihat_penjualan"}


class PenggunaFactory:
    PETA = {"admin": Admin, "kasir": Kasir}

    @classmethod
    def buat(cls, peran, id, username):
        if peran not in cls.PETA:
            raise ValueError("Peran tidak valid")
        return cls.PETA[peran](id, username)

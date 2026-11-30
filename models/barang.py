from abc import ABC, abstractmethod


class Barang(ABC):
    """Kelas abstrak: atribut & perilaku umum semua barang."""
    JENIS = ""

    def __init__(self, kode, nama, harga, stok, stok_min=5):
        if not str(kode).strip() or not str(nama).strip():
            raise ValueError("Kode dan nama barang wajib diisi")
        if harga <= 0:
            raise ValueError("Harga harus lebih dari nol")
        if stok < 0:
            raise ValueError("Stok tidak boleh negatif")
        if stok_min < 0:
            raise ValueError("Stok minimum tidak boleh negatif")
        self.kode = str(kode).strip()
        self.nama = str(nama).strip()
        self.harga = harga
        self.__stok = stok              # encapsulation: stok bersifat privat
        self.stok_min = stok_min

    @property
    def stok(self):
        return self.__stok

    def tambah_stok(self, jumlah):
        if jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari nol")
        self.__stok += jumlah

    def kurangi_stok(self, jumlah):
        if jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari nol")
        if jumlah > self.__stok:
            raise ValueError(f"Stok tidak cukup untuk {self.nama} (sisa {self.__stok})")
        self.__stok -= jumlah

    def atur_stok(self, stok_fisik):
        if stok_fisik < 0:
            raise ValueError("Stok fisik tidak boleh negatif")
        self.__stok = stok_fisik

    def stok_menipis(self):
        return 0 < self.__stok <= self.stok_min

    def status(self):
        if self.__stok == 0:
            return "habis"
        return "menipis" if self.stok_menipis() else "aman"

    def nilai_stok(self):
        return self.harga * self.__stok

    def data_khusus(self):
        return {}

    @abstractmethod
    def get_keterangan(self):           # polymorphism
        ...


class Laptop(Barang):                   # inheritance
    JENIS = "Laptop"

    def __init__(self, kode, nama, harga, stok, stok_min=5, ram=0):
        if ram <= 0:
            raise ValueError("Kapasitas RAM harus lebih dari nol")
        super().__init__(kode, nama, harga, stok, stok_min)
        self.ram = ram

    def get_keterangan(self):
        return f"RAM {self.ram} GB"

    def data_khusus(self):
        return {"ram": self.ram}


class HP(Barang):
    JENIS = "HP"

    def __init__(self, kode, nama, harga, stok, stok_min=5, memori=0):
        if memori <= 0:
            raise ValueError("Kapasitas memori harus lebih dari nol")
        super().__init__(kode, nama, harga, stok, stok_min)
        self.memori = memori

    def get_keterangan(self):
        return f"Memori {self.memori} GB"

    def data_khusus(self):
        return {"memori": self.memori}


class Aksesori(Barang):
    JENIS = "Aksesori"

    def get_keterangan(self):
        return "-"


class BarangFactory:
    """Membuat objek Barang yang sesuai jenisnya."""
    PETA = {"Laptop": Laptop, "HP": HP, "Aksesori": Aksesori}

    @classmethod
    def buat(cls, jenis, kode, nama, harga, stok, stok_min=5, ram=0, memori=0):
        if jenis not in cls.PETA:
            raise ValueError("Jenis barang tidak valid")
        if jenis == "Laptop":
            return Laptop(kode, nama, harga, stok, stok_min, ram=ram)
        if jenis == "HP":
            return HP(kode, nama, harga, stok, stok_min, memori=memori)
        return Aksesori(kode, nama, harga, stok, stok_min)

    @classmethod
    def dari_row(cls, r):
        return cls.buat(r["jenis"], r["kode"], r["nama"], r["harga"], r["stok"],
                        r["stok_min"], r["ram"] or 0, r["memori"] or 0)

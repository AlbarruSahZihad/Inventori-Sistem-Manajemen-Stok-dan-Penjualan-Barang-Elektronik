import re

KODE_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def ke_int(nilai, nama="Nilai"):
    """Ubah input form menjadi bilangan bulat, atau lempar ValueError."""
    try:
        return int(str(nilai).strip())
    except (ValueError, TypeError):
        raise ValueError(f"{nama} harus berupa bilangan bulat")


def rupiah(n):
    return "Rp " + f"{int(n or 0):,}".replace(",", ".")


def tgl(s):
    return (s or "").replace("T", " ")

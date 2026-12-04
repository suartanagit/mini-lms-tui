from abc import ABC, abstractmethod

from exceptions import DataTidakValidError


class Pengguna(ABC):
    """Kelas abstrak untuk semua pengguna LMS."""

    jumlah_dibuat = 0  # class attribute: penghitung objek pengguna yang dibuat

    def __init__(self, kode, nama, email, id_=None):
        self._id = id_
        self._kode = None
        self.__nama = None
        self.__email = None
        self.kode = kode          # lewat setter (validasi)
        self.nama = nama
        self.email = email
        Pengguna.jumlah_dibuat += 1

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, nilai):
        self._id = nilai

    @property
    def kode(self):
        return self._kode

    @kode.setter
    def kode(self, nilai):
        if not isinstance(nilai, str) or not nilai.strip():
            raise DataTidakValidError("kode", nilai, "tidak boleh kosong")
        self._kode = nilai.strip()

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        if not isinstance(nilai, str) or not nilai.strip():
            raise DataTidakValidError("nama", nilai, "tidak boleh kosong")
        self.__nama = nilai.strip()

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, nilai):
        if not isinstance(nilai, str) or not Pengguna.validasi_email(nilai):
            raise DataTidakValidError("email", nilai, "format harus nama@domain.tld")
        self.__email = nilai.strip()

    @staticmethod
    def validasi_email(email):
        bagian = email.strip().split("@")
        return len(bagian) == 2 and bool(bagian[0]) and "." in bagian[1]

    @abstractmethod
    def peran(self):
        """Mengembalikan nama peran pengguna (dipakai juga sebagai nilai kolom database)."""

    def __str__(self):
        return f"[{self.peran()}] {self.nama} <{self.email}>"

    def __eq__(self, lain):
        return isinstance(lain, Pengguna) and self.peran() == lain.peran() and self.kode == lain.kode

    def __hash__(self):
        return hash((self.peran(), self.kode))


class Instruktur(Pengguna):
    def __init__(self, kode, nama, email, keahlian="", id_=None):
        super().__init__(kode, nama, email, id_)
        self._keahlian = keahlian or ""

    @property
    def keahlian(self):
        return self._keahlian

    @keahlian.setter
    def keahlian(self, nilai):
        self._keahlian = (nilai or "").strip()

    def peran(self):  # override
        return "instruktur"


class Mahasiswa(Pengguna):
    def peran(self):  # override
        return "mahasiswa"
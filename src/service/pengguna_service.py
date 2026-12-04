from exceptions import DataTidakValidError
from model.pengguna import Instruktur, Mahasiswa


class PenggunaService:
    def __init__(self, pengguna_repo):
        self._repo = pengguna_repo

    def tambah(self, peran, kode, nama, email, keahlian=""):
        if peran == "instruktur":
            pengguna = Instruktur(kode, nama, email, keahlian)
        elif peran == "mahasiswa":
            pengguna = Mahasiswa(kode, nama, email)
        else:
            raise DataTidakValidError("peran", peran, "harus instruktur atau mahasiswa")
        return self._repo.tambah(pengguna)

    def daftar(self, peran=None):
        return self._repo.ambil_semua(peran)

    def ambil(self, id_):
        return self._repo.ambil_by_id(id_)

    def ubah(self, id_, nama=None, email=None, keahlian=None):
        pengguna = self._repo.ambil_by_id(id_)
        if nama:
            pengguna.nama = nama
        if email:
            pengguna.email = email
        if keahlian and isinstance(pengguna, Instruktur):
            pengguna.keahlian = keahlian
        self._repo.ubah(pengguna)
        return pengguna

    def hapus(self, id_):
        self._repo.hapus(id_)
from exceptions import DataTidakDitemukanError
from model.pengguna import Instruktur, Mahasiswa
from repository.base import BaseRepository


class PenggunaRepository(BaseRepository):
    @property
    def tabel(self):
        return "pengguna"

    @staticmethod
    def _ke_objek(baris):
        if baris["peran"] == "instruktur":
            return Instruktur(baris["kode"], baris["nama"], baris["email"], baris["keahlian"], id_=baris["id"])
        return Mahasiswa(baris["kode"], baris["nama"], baris["email"], id_=baris["id"])

    def tambah(self, pengguna):
        keahlian = getattr(pengguna, "keahlian", None)
        id_, _ = self._tulis(
            "INSERT INTO pengguna (kode, nama, email, peran, keahlian) VALUES (?, ?, ?, ?, ?)",
            (pengguna.kode, pengguna.nama, pengguna.email, pengguna.peran(), keahlian))
        pengguna.id = id_
        return pengguna

    def ambil_semua(self, peran=None):
        if peran:
            baris = self._baca("SELECT * FROM pengguna WHERE peran = ? ORDER BY id", (peran,))
        else:
            baris = self._baca("SELECT * FROM pengguna ORDER BY id")
        return [self._ke_objek(b) for b in baris]

    def ambil_by_id(self, id_):
        baris = self._baca_satu("SELECT * FROM pengguna WHERE id = ?", (id_,))
        if baris is None:
            raise DataTidakDitemukanError("pengguna", id_)
        return self._ke_objek(baris)

    def ubah(self, pengguna):
        keahlian = getattr(pengguna, "keahlian", None)
        _, jumlah = self._tulis("UPDATE pengguna SET kode = ?, nama = ?, email = ?, keahlian = ? WHERE id = ?",
                                (pengguna.kode, pengguna.nama, pengguna.email, keahlian, pengguna.id))
        if jumlah == 0:
            raise DataTidakDitemukanError("pengguna", pengguna.id)

    def hapus(self, id_):
        self._hapus_by_id(id_)
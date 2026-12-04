from exceptions import DataTidakDitemukanError
from model.konten import Konten
from repository.base import BaseRepository


class KontenRepository(BaseRepository):
    @property
    def tabel(self):
        return "konten"

    @staticmethod
    def ke_objek(baris):
        return Konten.buat(baris["tipe"], baris["judul"], modul_id=baris["modul_id"], id_=baris["id"],
                           durasi_menit=baris["durasi_menit"], jumlah_soal=baris["jumlah_soal"],
                           deadline=baris["deadline"], nilai_lulus=baris["nilai_lulus"])

    def tambah(self, konten):
        k = konten.kolom_spesifik()
        id_, _ = self._tulis(
            "INSERT INTO konten (modul_id, tipe, judul, durasi_menit, jumlah_soal, deadline, nilai_lulus) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (konten.modul_id, konten.tipe, konten.judul, k["durasi_menit"], k["jumlah_soal"], k["deadline"], k["nilai_lulus"]))
        konten.id = id_
        return konten

    def ambil_semua(self):
        return [self.ke_objek(b) for b in self._baca("SELECT * FROM konten ORDER BY id")]

    def ambil_by_modul(self, modul_id):
        return [self.ke_objek(b) for b in self._baca("SELECT * FROM konten WHERE modul_id = ? ORDER BY id", (modul_id,))]

    def ambil_by_id(self, id_):
        baris = self._baca_satu("SELECT * FROM konten WHERE id = ?", (id_,))
        if baris is None:
            raise DataTidakDitemukanError("konten", id_)
        return self.ke_objek(baris)

    def ubah(self, konten):
        k = konten.kolom_spesifik()
        _, jumlah = self._tulis(
            "UPDATE konten SET judul = ?, durasi_menit = ?, jumlah_soal = ?, deadline = ?, nilai_lulus = ? WHERE id = ?",
            (konten.judul, k["durasi_menit"], k["jumlah_soal"], k["deadline"], k["nilai_lulus"], konten.id))
        if jumlah == 0:
            raise DataTidakDitemukanError("konten", konten.id)

    def hapus(self, id_):
        self._hapus_by_id(id_)
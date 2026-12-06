from exceptions import DataTidakDitemukanError
from repository.base import BaseRepository


class PendaftaranRepository(BaseRepository):
    @property
    def tabel(self):
        return "pendaftaran"

    def tambah(self, course_id, mahasiswa_id):
        id_, _ = self._tulis("INSERT INTO pendaftaran (course_id, mahasiswa_id) VALUES (?, ?)", (course_id, mahasiswa_id))
        return id_

    def ambil_semua(self):
        return [dict(b) for b in self._baca("SELECT * FROM pendaftaran ORDER BY id")]

    def ambil_id_mahasiswa(self, course_id):
        baris = self._baca("SELECT mahasiswa_id FROM pendaftaran WHERE course_id = ? ORDER BY id", (course_id,))
        return [b["mahasiswa_id"] for b in baris]

    def ada(self, course_id, mahasiswa_id):
        baris = self._baca_satu("SELECT 1 FROM pendaftaran WHERE course_id = ? AND mahasiswa_id = ?",
                                (course_id, mahasiswa_id))
        return baris is not None

    def hapus_pasangan(self, course_id, mahasiswa_id):
        _, jumlah = self._tulis("DELETE FROM pendaftaran WHERE course_id = ? AND mahasiswa_id = ?",
                                (course_id, mahasiswa_id))
        if jumlah == 0:
            raise DataTidakDitemukanError("pendaftaran", f"{course_id}/{mahasiswa_id}")

    def hapus(self, id_):
        self._hapus_by_id(id_)
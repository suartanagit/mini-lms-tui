from exceptions import DataTidakDitemukanError
from model.course import Course, Modul
from repository.base import BaseRepository

_SELECT_COURSE = """
SELECT c.*, (SELECT COUNT(*) FROM pendaftaran p WHERE p.course_id = c.id) AS jumlah_peserta
FROM course c
"""


class CourseRepository(BaseRepository):
    @property
    def tabel(self):
        return "course"

    @staticmethod
    def _ke_objek(baris):
        return Course(baris["kode"], baris["judul"], baris["kapasitas"], baris["instruktur_id"],
                      id_=baris["id"], jumlah_peserta=baris["jumlah_peserta"])

    def tambah(self, course):
        id_, _ = self._tulis("INSERT INTO course (kode, judul, kapasitas, instruktur_id) VALUES (?, ?, ?, ?)",
                             (course.kode, course.judul, course.kapasitas, course.instruktur_id))
        course.id = id_
        return course

    def ambil_semua(self):
        return [self._ke_objek(b) for b in self._baca(_SELECT_COURSE + " ORDER BY c.id")]

    def ambil_by_id(self, id_):
        baris = self._baca_satu(_SELECT_COURSE + " WHERE c.id = ?", (id_,))
        if baris is None:
            raise DataTidakDitemukanError("course", id_)
        return self._ke_objek(baris)

    def ubah(self, course):
        _, jumlah = self._tulis("UPDATE course SET kode = ?, judul = ?, kapasitas = ? WHERE id = ?",
                                (course.kode, course.judul, course.kapasitas, course.id))
        if jumlah == 0:
            raise DataTidakDitemukanError("course", course.id)

    def hapus(self, id_):
        self._hapus_by_id(id_)
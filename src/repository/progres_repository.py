from exceptions import DataTidakDitemukanError
from model.progres import Progres
from repository.base import BaseRepository
from repository.konten_repository import KontenRepository

_SELECT_PROGRES = """
SELECT pr.id AS progres_id, pr.mahasiswa_id, pr.status, pr.nilai AS nilai_progres,
       k.id, k.modul_id, k.tipe, k.judul, k.durasi_menit, k.jumlah_soal, k.deadline, k.nilai_lulus
FROM progres pr
JOIN konten k ON k.id = pr.konten_id
JOIN modul m ON m.id = k.modul_id
"""

_KONTEN_COURSE = "SELECT k.id FROM konten k JOIN modul m ON m.id = k.modul_id WHERE m.course_id = ?"


class ProgresRepository(BaseRepository):
    @property
    def tabel(self):
        return "progres"

    @staticmethod
    def _ke_objek(baris):
        return Progres(baris["mahasiswa_id"], KontenRepository.ke_objek(baris), status=baris["status"],
                       nilai=baris["nilai_progres"], id_=baris["progres_id"])

    def tambah(self, progres):
        id_, _ = self._tulis("INSERT INTO progres (mahasiswa_id, konten_id, status, nilai) VALUES (?, ?, ?, ?)",
                             (progres.mahasiswa_id, progres.konten.id, progres.status, progres.nilai))
        return id_

    def buat_yang_belum_ada(self, mahasiswa_id, course_id):
        """Membuat baris progres 'belum' untuk setiap konten course yang belum punya progres."""
        self._tulis("INSERT OR IGNORE INTO progres (mahasiswa_id, konten_id, status, nilai) "
                    "SELECT ?, k.id, 'belum', NULL FROM konten k JOIN modul m ON m.id = k.modul_id WHERE m.course_id = ?",
                    (mahasiswa_id, course_id))

    def ambil_semua(self):
        return [self._ke_objek(b) for b in self._baca(_SELECT_PROGRES + " ORDER BY pr.id")]

    def ambil_by_mahasiswa_course(self, mahasiswa_id, course_id):
        baris = self._baca(_SELECT_PROGRES + " WHERE pr.mahasiswa_id = ? AND m.course_id = ? ORDER BY k.id",
                           (mahasiswa_id, course_id))
        return [self._ke_objek(b) for b in baris]

    def ambil_by_mahasiswa_konten(self, mahasiswa_id, konten_id):
        baris = self._baca_satu(_SELECT_PROGRES + " WHERE pr.mahasiswa_id = ? AND k.id = ?", (mahasiswa_id, konten_id))
        if baris is None:
            raise DataTidakDitemukanError("progres", f"{mahasiswa_id}/{konten_id}")
        return self._ke_objek(baris)

    def ubah(self, progres):
        _, jumlah = self._tulis("UPDATE progres SET status = ?, nilai = ? WHERE id = ?",
                                (progres.status, progres.nilai, progres.id))
        if jumlah == 0:
            raise DataTidakDitemukanError("progres", progres.id)

    def hapus(self, id_):
        self._hapus_by_id(id_)

    def hapus_by_mahasiswa_course(self, mahasiswa_id, course_id):
        self._tulis(f"DELETE FROM progres WHERE mahasiswa_id = ? AND konten_id IN ({_KONTEN_COURSE})",
                    (mahasiswa_id, course_id))
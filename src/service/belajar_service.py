from exceptions import (BelumTerdaftarError, DataTidakValidError, KapasitasPenuhError,
                        SudahTerdaftarError)
from model.pengguna import Mahasiswa


class BelajarService:
    """Logika bisnis pendaftaran course dan progres belajar mahasiswa."""

    def __init__(self, pendaftaran_repo, progres_repo, course_repo, modul_repo, konten_repo, pengguna_repo):
        self._pendaftaran = pendaftaran_repo
        self._progres = progres_repo
        self._course = course_repo
        self._modul = modul_repo
        self._konten = konten_repo
        self._pengguna = pengguna_repo

    def _ambil_mahasiswa(self, mahasiswa_id):
        mahasiswa = self._pengguna.ambil_by_id(mahasiswa_id)
        if not isinstance(mahasiswa, Mahasiswa):
            raise DataTidakValidError("mahasiswa_id", mahasiswa_id, "pengguna tersebut bukan mahasiswa")
        return mahasiswa

    def _pastikan_terdaftar(self, course, mahasiswa):
        if not self._pendaftaran.ada(course.id, mahasiswa.id):
            raise BelumTerdaftarError(course.kode, mahasiswa.kode)

    # ---- pendaftaran ----
    def daftar_course(self, course_id, mahasiswa_id):
        mahasiswa = self._ambil_mahasiswa(mahasiswa_id)
        course = self._course.ambil_by_id(course_id)
        if self._pendaftaran.ada(course_id, mahasiswa_id):
            raise SudahTerdaftarError(course.kode, mahasiswa.kode)
        if course.penuh:
            raise KapasitasPenuhError(course.kode, course.kapasitas)
        self._pendaftaran.tambah(course_id, mahasiswa_id)
        return mahasiswa, course

    def daftar_peserta(self, course_id):
        course = self._course.ambil_by_id(course_id)
        peserta = [self._pengguna.ambil_by_id(i) for i in self._pendaftaran.ambil_id_mahasiswa(course_id)]
        return course, peserta

    def batalkan_pendaftaran(self, course_id, mahasiswa_id):
        mahasiswa = self._ambil_mahasiswa(mahasiswa_id)
        course = self._course.ambil_by_id(course_id)
        self._pastikan_terdaftar(course, mahasiswa)
        self._progres.hapus_by_mahasiswa_course(mahasiswa_id, course_id)
        self._pendaftaran.hapus_pasangan(course_id, mahasiswa_id)
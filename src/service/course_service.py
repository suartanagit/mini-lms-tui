from exceptions import DataTidakValidError
from model.course import Course, Modul
from model.konten import Konten
from model.pengguna import Instruktur


class CourseService:
    """Logika bisnis pengelolaan course, modul, dan konten."""

    def __init__(self, course_repo, modul_repo, konten_repo, pengguna_repo):
        self._course_repo = course_repo
        self._modul_repo = modul_repo
        self._konten_repo = konten_repo
        self._pengguna_repo = pengguna_repo

    # ---- course ----
    def buat_course(self, instruktur_id, kode, judul, kapasitas):
        instruktur = self._pengguna_repo.ambil_by_id(instruktur_id)
        if not isinstance(instruktur, Instruktur):
            raise DataTidakValidError("instruktur_id", instruktur_id, "pengguna tersebut bukan instruktur")
        course = self._course_repo.tambah(Course(kode, judul, kapasitas, instruktur_id))
        self._modul_repo.tambah(Modul("Pengantar", course_id=course.id))   # composition: modul awal ikut dibuat
        return course

    def daftar_course(self):
        return self._course_repo.ambil_semua()

    def detail_course(self, course_id):
        course = self._course_repo.ambil_by_id(course_id)
        moduls = []
        for modul in self._modul_repo.ambil_by_course(course_id):
            konten = self._konten_repo.ambil_by_modul(modul.id)
            moduls.append(Modul(modul.judul, course_id=course_id, id_=modul.id, daftar_konten=konten))
        instruktur = self._pengguna_repo.ambil_by_id(course.instruktur_id)
        return Course(course.kode, course.judul, course.kapasitas, course.instruktur_id, id_=course.id,
                      jumlah_peserta=course.jumlah_peserta, daftar_modul=moduls), instruktur

    def ubah_course(self, course_id, judul=None, kapasitas=None):
        course = self._course_repo.ambil_by_id(course_id)
        if judul:
            course.judul = judul
        if kapasitas is not None:
            course.kapasitas = kapasitas
        self._course_repo.ubah(course)
        return course

    def hapus_course(self, course_id):
        self._course_repo.hapus(course_id)
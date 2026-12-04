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

    # ---- modul ----
    def tambah_modul(self, course_id, judul):
        self._course_repo.ambil_by_id(course_id)          # memastikan course ada
        return self._modul_repo.tambah(Modul(judul, course_id=course_id))

    def ubah_modul(self, modul_id, judul):
        modul = self._modul_repo.ambil_by_id(modul_id)
        modul.judul = judul
        self._modul_repo.ubah(modul)
        return modul

    def hapus_modul(self, modul_id):
        self._modul_repo.hapus(modul_id)

    # ---- konten ----
    def tambah_konten(self, modul_id, tipe, judul, **kolom):
        self._modul_repo.ambil_by_id(modul_id)            # memastikan modul ada
        konten = Konten.buat(tipe, judul, modul_id=modul_id, **kolom)
        return self._konten_repo.tambah(konten)

    def ambil_konten(self, konten_id):
        return self._konten_repo.ambil_by_id(konten_id)

    def ubah_konten(self, konten_id, judul=None, **kolom):
        konten = self._konten_repo.ambil_by_id(konten_id)
        if judul:
            konten.judul = judul
        for nama, nilai in kolom.items():
            if nilai is not None and hasattr(konten, nama):
                setattr(konten, nama, nilai)
        self._konten_repo.ubah(konten)
        return konten

    def hapus_konten(self, konten_id):
        self._konten_repo.hapus(konten_id)
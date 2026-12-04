from exceptions import DataTidakValidError


class Modul:
    def __init__(self, judul, course_id=None, id_=None, daftar_konten=None):
        self._id = id_
        self._course_id = course_id
        self.__judul = None
        self.judul = judul
        self._daftar_konten = list(daftar_konten or [])

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, nilai):
        self._id = nilai

    @property
    def course_id(self):
        return self._course_id

    @property
    def judul(self):
        return self.__judul

    @judul.setter
    def judul(self, nilai):
        if not isinstance(nilai, str) or not nilai.strip():
            raise DataTidakValidError("judul modul", nilai, "tidak boleh kosong")
        self.__judul = nilai.strip()

    @property
    def daftar_konten(self):
        return list(self._daftar_konten)

    def __str__(self):
        return f"Modul {self.judul} ({len(self._daftar_konten)} konten)"


class Course:
    def __init__(self, kode, judul, kapasitas, instruktur_id, id_=None, jumlah_peserta=0, daftar_modul=None):
        self._id = id_
        self._kode = None
        self.__judul = None
        self.__kapasitas = 0
        self._instruktur_id = instruktur_id
        self._jumlah_peserta = jumlah_peserta
        self._daftar_modul = list(daftar_modul or [])
        self.kode = kode
        self.judul = judul
        self.kapasitas = kapasitas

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
            raise DataTidakValidError("kode course", nilai, "tidak boleh kosong")
        self._kode = nilai.strip()

    @property
    def judul(self):
        return self.__judul

    @judul.setter
    def judul(self, nilai):
        if not isinstance(nilai, str) or not nilai.strip():
            raise DataTidakValidError("judul course", nilai, "tidak boleh kosong")
        self.__judul = nilai.strip()

    @property
    def kapasitas(self):
        return self.__kapasitas

    @kapasitas.setter
    def kapasitas(self, nilai):
        if isinstance(nilai, bool) or not isinstance(nilai, int):
            raise DataTidakValidError("kapasitas", nilai, "harus berupa bilangan bulat")
        if nilai <= 0:
            raise DataTidakValidError("kapasitas", nilai, "harus lebih dari 0")
        if nilai < self._jumlah_peserta:
            raise DataTidakValidError("kapasitas", nilai, f"kurang dari jumlah peserta saat ini ({self._jumlah_peserta})")
        self.__kapasitas = nilai

    @property
    def instruktur_id(self):
        return self._instruktur_id

    @property
    def jumlah_peserta(self):
        return self._jumlah_peserta

    @property
    def penuh(self):
        return self._jumlah_peserta >= self.__kapasitas

    @property
    def daftar_modul(self):
        return list(self._daftar_modul)

    def semua_konten(self):
        return [k for m in self._daftar_modul for k in m.daftar_konten]

    def __eq__(self, lain):
        return isinstance(lain, Course) and self._kode == lain._kode

    def __hash__(self):
        return hash(self._kode)

    def __str__(self):
        return f"Course {self._kode} - {self.judul} ({self._jumlah_peserta}/{self.kapasitas})"
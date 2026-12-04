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
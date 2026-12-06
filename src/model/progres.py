from exceptions import DataTidakValidError, NilaiDiperlukanError


class Progres:
    """Progres satu mahasiswa pada satu konten."""

    def __init__(self, mahasiswa_id, konten, status="belum", nilai=None, id_=None):
        self._id = id_
        self._mahasiswa_id = mahasiswa_id
        self._konten = konten
        self._status = status
        self.__nilai = None
        if nilai is not None:
            self.nilai = nilai

    @property
    def id(self):
        return self._id

    @property
    def mahasiswa_id(self):
        return self._mahasiswa_id

    @property
    def konten(self):
        return self._konten

    @property
    def status(self):
        return self._status

    @property
    def selesai(self):
        return self._status == "selesai"

    @property
    def nilai(self):
        return self.__nilai

    @nilai.setter
    def nilai(self, nilai):
        if isinstance(nilai, bool) or not isinstance(nilai, (int, float)):
            raise DataTidakValidError("nilai", nilai, "harus berupa angka")
        if not 0 <= nilai <= 100:
            raise DataTidakValidError("nilai", nilai, "harus di antara 0 dan 100")
        self.__nilai = nilai

    def selesaikan(self, nilai=None):
        if self._konten.dapat_dinilai:           # polimorfisme: Kuis/Tugas True, Video False
            if nilai is None:
                raise NilaiDiperlukanError(self._konten.judul)
            self.nilai = nilai
            self._status = "selesai" if self._konten.lulus(nilai) else "ulang"
        else:
            self._status = "selesai"

    def reset(self):
        self._status = "belum"
        self.__nilai = None

    def __str__(self):
        return f"{self._konten.judul} | {self._status} | nilai={self.nilai}"
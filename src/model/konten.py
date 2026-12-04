from abc import ABC, abstractmethod
from datetime import datetime

from exceptions import DataTidakValidError


def _angka_positif(field, nilai):
    if isinstance(nilai, bool) or not isinstance(nilai, int):
        raise DataTidakValidError(field, nilai, "harus berupa bilangan bulat")
    if nilai <= 0:
        raise DataTidakValidError(field, nilai, "harus lebih dari 0")
    return nilai


class DapatDinilaiMixin:
    """Mixin: perilaku penilaian untuk konten yang memiliki nilai (kuis dan tugas)."""

    dapat_dinilai = True
    _nilai_lulus = 0

    @property
    def nilai_lulus(self):
        return self._nilai_lulus

    @nilai_lulus.setter
    def nilai_lulus(self, nilai):
        if isinstance(nilai, bool) or not isinstance(nilai, int):
            raise DataTidakValidError("nilai_lulus", nilai, "harus berupa bilangan bulat")
        if not 0 <= nilai <= 100:
            raise DataTidakValidError("nilai_lulus", nilai, "harus di antara 0 dan 100")
        self._nilai_lulus = nilai

    def lulus(self, nilai):
        return nilai >= self._nilai_lulus


class Konten(ABC):
    """Kelas abstrak konten pembelajaran dalam sebuah modul."""

    dapat_dinilai = False  # class attribute, di-override oleh mixin
    jumlah_dibuat = 0

    def __init__(self, judul, modul_id=None, id_=None):
        self._id = id_
        self._modul_id = modul_id
        self.__judul = None
        self.judul = judul
        Konten.jumlah_dibuat += 1

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, nilai):
        self._id = nilai

    @property
    def modul_id(self):
        return self._modul_id

    @modul_id.setter
    def modul_id(self, nilai):
        self._modul_id = nilai

    @property
    def judul(self):
        return self.__judul

    @judul.setter
    def judul(self, nilai):
        if not isinstance(nilai, str) or not nilai.strip():
            raise DataTidakValidError("judul", nilai, "tidak boleh kosong")
        self.__judul = nilai.strip()

    @property
    @abstractmethod
    def tipe(self):
        """Nama tipe konten (video/kuis/tugas); sama dengan nilai kolom database."""

    @abstractmethod
    def deskripsi(self):
        """Deskripsi singkat konten untuk ditampilkan."""

    @abstractmethod
    def kolom_spesifik(self):
        """Nilai kolom khusus tiap tipe untuk disimpan di database."""

    @classmethod
    def buat(cls, tipe, judul, modul_id=None, id_=None, durasi_menit=None,
             jumlah_soal=None, deadline=None, nilai_lulus=None):
        """Alternative constructor (factory) berdasarkan nama tipe."""
        if tipe == "video":
            return Video(judul, durasi_menit, modul_id, id_)
        if tipe == "kuis":
            return Kuis(judul, jumlah_soal, nilai_lulus, modul_id, id_)
        if tipe == "tugas":
            return Tugas(judul, deadline, nilai_lulus, modul_id, id_)
        raise DataTidakValidError("tipe", tipe, "harus video, kuis, atau tugas")
        
    def __str__(self):
        return f"[{self.tipe}] {self.judul} - {self.deskripsi()}"


class Video(Konten):
    def __init__(self, judul, durasi_menit, modul_id=None, id_=None):
        super().__init__(judul, modul_id, id_)
        self.__durasi = None
        self.durasi_menit = durasi_menit

    @property
    def durasi_menit(self):
        return self.__durasi

    @durasi_menit.setter
    def durasi_menit(self, nilai):
        self.__durasi = _angka_positif("durasi_menit", nilai)

    @property
    def tipe(self):
        return "video"

    def deskripsi(self):  # override
        return f"{self.durasi_menit} menit"

    def kolom_spesifik(self):  # override
        return {"durasi_menit": self.durasi_menit, "jumlah_soal": None, "deadline": None, "nilai_lulus": None}


class Kuis(DapatDinilaiMixin, Konten):
    def __init__(self, judul, jumlah_soal, nilai_lulus, modul_id=None, id_=None):
        super().__init__(judul, modul_id, id_)
        self.__jumlah_soal = None
        self.jumlah_soal = jumlah_soal
        self.nilai_lulus = nilai_lulus

    @property
    def jumlah_soal(self):
        return self.__jumlah_soal

    @jumlah_soal.setter
    def jumlah_soal(self, nilai):
        self.__jumlah_soal = _angka_positif("jumlah_soal", nilai)

    @property
    def tipe(self):
        return "kuis"

    def deskripsi(self):  # override
        return f"{self.jumlah_soal} soal, lulus >= {self.nilai_lulus}"

    def kolom_spesifik(self):  # override
        return {"durasi_menit": None, "jumlah_soal": self.jumlah_soal, "deadline": None, "nilai_lulus": self.nilai_lulus}


class Tugas(DapatDinilaiMixin, Konten):
    def __init__(self, judul, deadline, nilai_lulus, modul_id=None, id_=None):
        super().__init__(judul, modul_id, id_)
        self._deadline = None
        self.deadline = deadline
        self.nilai_lulus = nilai_lulus

    @property
    def deadline(self):
        return self._deadline

    @deadline.setter
    def deadline(self, nilai):
        try:
            datetime.strptime(nilai, "%Y-%m-%d")
        except (TypeError, ValueError) as e:
            raise DataTidakValidError("deadline", nilai, "format harus YYYY-MM-DD") from e
        self._deadline = nilai

    @property
    def tipe(self):
        return "tugas"

    def deskripsi(self):  # override
        return f"deadline {self.deadline}, lulus >= {self.nilai_lulus}"

    def kolom_spesifik(self):  # override
        return {"durasi_menit": None, "jumlah_soal": None, "deadline": self.deadline, "nilai_lulus": self.nilai_lulus}
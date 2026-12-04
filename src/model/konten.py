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

    def __str__(self):
        return f"[{self.tipe}] {self.judul} - {self.deskripsi()}"
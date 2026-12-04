import sqlite3
from abc import ABC, abstractmethod
from contextlib import closing

from exceptions import (DataDuplikatError, DataMasihDipakaiError, DataTidakDitemukanError,
                        DataTidakValidError, RepositoriError)


class BaseRepository(ABC):
    """Kelas abstrak repository: satu-satunya tempat yang berbicara langsung dengan sqlite3.

    Semua query memakai parameter (tanda ?), dan error sqlite3 diubah menjadi custom exception.
    """

    def __init__(self, db):
        self._db = db

    @property
    @abstractmethod
    def tabel(self):
        """Nama tabel utama repository (konstanta internal, bukan input pengguna)."""

    @abstractmethod
    def ambil_semua(self):
        """Mengembalikan seluruh data (Read)."""

    @abstractmethod
    def hapus(self, id_):
        """Menghapus data berdasarkan id (Delete)."""

    def _baca(self, sql, params=()):
        try:
            with closing(self._db.koneksi()) as conn:
                return conn.execute(sql, params).fetchall()
        except sqlite3.Error as e:
            raise RepositoriError("baca", str(e)) from e

    def _baca_satu(self, sql, params=()):
        baris = self._baca(sql, params)
        return baris[0] if baris else None

    def _tulis(self, sql, params=()):
        """Menjalankan INSERT/UPDATE/DELETE; mengembalikan (lastrowid, rowcount)."""
        try:
            with closing(self._db.koneksi()) as conn, conn:
                kursor = conn.execute(sql, params)
                return kursor.lastrowid, kursor.rowcount
        except sqlite3.IntegrityError as e:
            self._terjemahkan_integritas(sql, e)
        except sqlite3.Error as e:
            raise RepositoriError("tulis", str(e)) from e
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

    def _terjemahkan_integritas(self, sql, e):
        pesan = str(e)
        if "UNIQUE" in pesan:
            raise DataDuplikatError(self.tabel, pesan.split(":")[-1].strip().split(".")[-1]) from e
        if "FOREIGN KEY" in pesan and sql.lstrip().upper().startswith("DELETE"):
            raise DataMasihDipakaiError(self.tabel) from e
        raise DataTidakValidError(self.tabel, None, f"melanggar aturan database ({pesan})") from e

    def _hapus_by_id(self, id_):
        _, jumlah = self._tulis(f"DELETE FROM {self.tabel} WHERE id = ?", (id_,))
        if jumlah == 0:
            raise DataTidakDitemukanError(self.tabel, id_)
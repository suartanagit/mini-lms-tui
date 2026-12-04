import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "lms.db"

SKEMA = """
CREATE TABLE IF NOT EXISTS pengguna (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    kode     TEXT NOT NULL UNIQUE,
    nama     TEXT NOT NULL,
    email    TEXT NOT NULL UNIQUE,
    peran    TEXT NOT NULL CHECK (peran IN ('instruktur', 'mahasiswa')),
    keahlian TEXT
);
CREATE TABLE IF NOT EXISTS course (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    kode          TEXT NOT NULL UNIQUE,
    judul         TEXT NOT NULL,
    kapasitas     INTEGER NOT NULL CHECK (kapasitas > 0),
    instruktur_id INTEGER NOT NULL REFERENCES pengguna(id)
);
CREATE TABLE IF NOT EXISTS modul (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id INTEGER NOT NULL REFERENCES course(id) ON DELETE CASCADE,
    judul     TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS konten (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    modul_id     INTEGER NOT NULL REFERENCES modul(id) ON DELETE CASCADE,
    tipe         TEXT NOT NULL CHECK (tipe IN ('video', 'kuis', 'tugas')),
    judul        TEXT NOT NULL,
    durasi_menit INTEGER,
    jumlah_soal  INTEGER,
    deadline     TEXT,
    nilai_lulus  INTEGER
);
CREATE TABLE IF NOT EXISTS pendaftaran (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id    INTEGER NOT NULL REFERENCES course(id) ON DELETE CASCADE,
    mahasiswa_id INTEGER NOT NULL REFERENCES pengguna(id) ON DELETE CASCADE,
    UNIQUE (course_id, mahasiswa_id)
);
CREATE TABLE IF NOT EXISTS progres (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    mahasiswa_id INTEGER NOT NULL REFERENCES pengguna(id) ON DELETE CASCADE,
    konten_id    INTEGER NOT NULL REFERENCES konten(id) ON DELETE CASCADE,
    status       TEXT NOT NULL DEFAULT 'belum' CHECK (status IN ('belum', 'selesai', 'ulang')),
    nilai        INTEGER CHECK (nilai IS NULL OR (nilai >= 0 AND nilai <= 100)),
    UNIQUE (mahasiswa_id, konten_id)
);
"""


DATA_CONTOH = {
    "pengguna": [
        ("I01", "Dr. Sari", "sari@kampus.ac.id", "instruktur", "Python"),
        ("I02", "Pak Adi", "adi@kampus.ac.id", "instruktur", "Basis Data"),
        ("2301", "Budi", "budi@mail.com", "mahasiswa", None),
        ("2302", "Ani", "ani@mail.com", "mahasiswa", None),
        ("2303", "Caca", "caca@mail.com", "mahasiswa", None),
    ],
    "course": [
        ("PBO-01", "Pemrograman Berorientasi Objek", 2, 1),
        ("BD-01", "Basis Data Dasar", 30, 2),
    ],
    "modul": [(1, "Pengantar"), (1, "Dasar OOP"), (2, "Pengantar")],
    "konten": [
        (2, "video", "Pengenalan Class", 12, None, None, None),
        (2, "kuis", "Kuis Class", None, 10, None, 70),
        (2, "tugas", "Tugas Inheritance", None, None, "2026-12-20", 75),
        (3, "video", "Apa itu Basis Data", 15, None, None, None),
    ],
    "pendaftaran": [(1, 3), (1, 4)],
}


class Database:
    """Mengelola lokasi file dan koneksi SQLite."""

    def __init__(self, path=DB_PATH):
        self._path = Path(path)

    @property
    def path(self):
        return self._path

    def sudah_ada(self):
        return self._path.exists()

    def koneksi(self):
        self._path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self._path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def inisialisasi(self, data_contoh=False):
        with closing(self.koneksi()) as conn, conn:
            conn.executescript(SKEMA)
            if data_contoh:
                self._isi_data_contoh(conn)

    @staticmethod
    def _isi_data_contoh(conn):
        conn.executemany("INSERT INTO pengguna (kode, nama, email, peran, keahlian) VALUES (?, ?, ?, ?, ?)", DATA_CONTOH["pengguna"])
        conn.executemany("INSERT INTO course (kode, judul, kapasitas, instruktur_id) VALUES (?, ?, ?, ?)", DATA_CONTOH["course"])
        conn.executemany("INSERT INTO modul (course_id, judul) VALUES (?, ?)", DATA_CONTOH["modul"])
        conn.executemany("INSERT INTO konten (modul_id, tipe, judul, durasi_menit, jumlah_soal, deadline, nilai_lulus) "
                         "VALUES (?, ?, ?, ?, ?, ?, ?)", DATA_CONTOH["konten"])
        conn.executemany("INSERT INTO pendaftaran (course_id, mahasiswa_id) VALUES (?, ?)", DATA_CONTOH["pendaftaran"])
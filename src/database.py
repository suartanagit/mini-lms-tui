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

    def inisialisasi(self):
        with closing(self.koneksi()) as conn, conn:
            conn.executescript(SKEMA)
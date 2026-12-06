# Mini LMS (TUI + SQLite)

Aplikasi Text-based User Interface (TUI) berorientasi objek untuk mengelola pembelajaran daring sederhana (Mini LMS), terhubung dengan basis data SQLite.

## a. Deskripsi Aplikasi dan Studi Kasus

_(menyusul)_

## b. Daftar Class, Tanggung Jawab, dan Hubungan Antar-class
### Daftar class

| Layer | Class | Tanggung jawab | Berelasi dengan |
|---|---|---|---|
| model | `Pengguna` (abstrak) | Data dasar pengguna (kode, nama, email), validasi, `peran()` abstrak | diturunkan oleh `Instruktur`, `Mahasiswa` |
| model | `Instruktur` | Pengguna pengampu course; menyimpan keahlian | inheritance dari `Pengguna`; mengampu `Course` (association) |
| model | `Mahasiswa` | Pengguna peserta course | inheritance dari `Pengguna`; mendaftar ke `Course` (aggregation), memiliki `Progres` (association) |
| model | `Konten` (abstrak) | Data dasar konten, `deskripsi()` dan `kolom_spesifik()` abstrak, factory `buat()` | diturunkan oleh `Video`, `Kuis`, `Tugas` |
| model | `DapatDinilaiMixin` | Perilaku `lulus()` dan `nilai_lulus` untuk konten bernilai | dipakai `Kuis` dan `Tugas` |
| model | `Video`, `Kuis`, `Tugas` | Konten dengan atribut khusus (durasi, jumlah soal, deadline) | inheritance dari `Konten` |
| model | `Modul` | Mengelompokkan konten | `Course` memuat `Modul` (composition); `Modul` memuat `Konten` (composition) |
| model | `Course` | Data course, kapasitas, dan validasinya | `Modul` (composition), `Mahasiswa` (aggregation), `Instruktur` (association) |
| model | `Progres` | Status dan nilai satu mahasiswa pada satu konten; `selesaikan()` dan `reset()` | `Mahasiswa` (id), `Konten` (association) |
| repository | `Database` | Lokasi file, koneksi SQLite (`PRAGMA foreign_keys`), pembuatan skema dan data contoh | dipakai semua repository |
| repository | `BaseRepository` (abstrak) | Eksekusi query berparameter, penerjemahan error `sqlite3` menjadi custom exception | diturunkan semua repository |
| repository | `PenggunaRepository`, `CourseRepository`, `ModulRepository`, `KontenRepository`, `PendaftaranRepository`, `ProgresRepository` | CRUD tiap tabel; memetakan baris database menjadi objek model | `BaseRepository`, model terkait |
| service | `PenggunaService` | Aturan bisnis pengguna (pemilihan peran, ubah sebagian field) | `PenggunaRepository` |
| service | `CourseService` | Pembuatan course (+ modul awal), pengelolaan modul dan konten, detail course | repository course, modul, konten, pengguna |
| service | `BelajarService` | Pendaftaran (kapasitas, duplikasi), progres, persentase penyelesaian | repository pendaftaran, progres, course, modul, konten, pengguna |
| ui | `AplikasiTUI` | Menu berulang, input, dan tampilan (tabel, pohon, panel) memakai `rich` | tiga service |
| - | `LMSError` dan turunannya | Hierarki custom exception | dimunculkan model, repository, service; ditangkap `AplikasiTUI` |


## c. Struktur Basis Data

_(menyusul)_

## d. Daftar Fitur dan Tangkapan Layar

_(menyusul)_

## e. Pembagian Tugas Anggota

_(menyusul)_

## f. Cara Instalasi dan Menjalankan Aplikasi

_(menyusul)_
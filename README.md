# Mini LMS (TUI + SQLite)

Aplikasi Text-based User Interface (TUI) berorientasi objek untuk mengelola pembelajaran daring sederhana (Mini LMS), terhubung dengan basis data SQLite.

## a. Deskripsi Aplikasi dan Studi Kasus
Aplikasi **Text-based User Interface (TUI)** mini-lms-tui berorientasi objek untuk mengelola pembelajaran daring sederhana (Mini LMS). Proyek ini melanjutkan Mini LMS dari UTS dan tugas Exception Handling, lalu dikembangkan dengan basis data **SQLite**, pemisahan layer **model, repository, dan service**, serta antarmuka menu berbasis teks.

**Studi kasus No. 7: Mini LMS.** Course terdiri atas beberapa modul, dan setiap modul berisi konten berupa video, kuis, atau tugas. Pengguna berperan sebagai instruktur atau mahasiswa. Progres mahasiswa dicatat per konten.


Alur utama sistem:
1. Instruktur dan mahasiswa didaftarkan sebagai pengguna.
2. Instruktur membuat course, menambah modul, lalu mengisi modul dengan video, kuis, atau tugas.
3. Mahasiswa didaftarkan ke course. Jumlah peserta dibatasi oleh kapasitas course dan satu mahasiswa tidak dapat mendaftar dua kali.
4. Mahasiswa menyelesaikan konten satu per satu. Video langsung selesai, sedangkan kuis dan tugas wajib disertai nilai: nilai di atas atau sama dengan nilai lulus menghasilkan status `selesai`, selain itu `ulang`.
5. Persentase penyelesaian course dihitung dari jumlah konten yang berstatus `selesai`.

Semua penolakan data dan pelanggaran aturan bisnis dilaporkan sebagai custom exception turunan `LMSError`, lalu ditampilkan oleh lapisan TUI sebagai pesan kesalahan tanpa membuat program berhenti.

### Penerapan pilar OOP

| Pilar | Penerapan | Lokasi |
|---|---|---|
| Encapsulation | Atribut private (`self.__nama`) dan protected (`self._id`) diakses lewat `@property`; setter memvalidasi dan memunculkan exception | `model/pengguna.py`, `model/konten.py`, `model/course.py`, `model/progres.py` |
| Inheritance | `Instruktur` dan `Mahasiswa` mewarisi `Pengguna`; `Video`, `Kuis`, `Tugas` mewarisi `Konten`; `DapatDinilaiMixin` dipakai bersama `Kuis` dan `Tugas` (multiple inheritance) | `model/` |
| Polymorphism | Method `peran()`, `deskripsi()`, dan `kolom_spesifik()` di-override tiap subclass; `Progres.selesaikan()` bergantung pada `konten.dapat_dinilai` tanpa `if` per tipe | `model/konten.py`, `model/progres.py` |
| Abstraksi | `Pengguna(ABC)`, `Konten(ABC)`, dan `BaseRepository(ABC)` dengan `@abstractmethod` | `model/`, `repository/base.py` |


## b. Daftar Class, Tanggung Jawab, dan Hubungan Antar-class

### Arsitektur layer

![Arsitektur Layer](docs/diagram/arsitektur-layer.png)

Aturan antarlayer: TUI hanya memanggil service; service berisi aturan bisnis dan memanggil repository; repository adalah satu-satunya tempat yang menulis SQL; model berisi data dan aturan validasi dan tidak mengenal database maupun tampilan. Hanya `ui/tui.py` yang memakai `console.print` dan input pengguna.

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
| service | `BelajarService` | Pendaftaran (kapasitas, dupliAkasi), progres, persentase penyelesaian | repository pendaftaran, progres, course, modul, konten, pengguna |
| ui | `AplikasiTUI` | Layar berposisi tetap (menu samping, panel daftar, bilah perintah) yang digambar ulang setiap input; data dipilih dari tabel bernomor, isian divalidasi langsung, dan penghapusan meminta konfirmasi; memakai `rich` | tiga service |
| ui | `Batal` | Exception internal UI untuk membatalkan form atau pilihan (pengguna mengetik `0`); bukan kesalahan sehingga tidak diturunkan dari `LMSError` | dimunculkan dan ditangkap `AplikasiTUI` |
| - | `LMSError` dan turunannya | Hierarki custom exception | dimunculkan model, repository, service; ditangkap `AplikasiTUI` |

### Relasi antar-class

![Class Diagram](docs/diagram/class-diagram.png)

### Hierarki custom exception

| Exception | Induk | Dimunculkan saat |
|---|---|---|
| `LMSError` | `Exception` | base exception aplikasi |
| `DataTidakValidError` | `LMSError`, `ValueError` | setter menolak data (kosong, format salah, di luar rentang) |
| `DataTidakDitemukanError` | `LMSError` | id tidak ada di database |
| `DataDuplikatError` | `LMSError` | melanggar kolom `UNIQUE` (kode atau email pengguna, kode course) |
| `DataMasihDipakaiError` | `LMSError` | menghapus data yang masih dirujuk (misalnya instruktur yang masih mengampu course) |
| `KapasitasPenuhError` | `LMSError` | mendaftar ke course yang sudah penuh |
| `SudahTerdaftarError` | `LMSError` | mendaftar dua kali ke course yang sama |
| `BelumTerdaftarError` | `LMSError` | mengakses progres atau batal daftar di course yang belum diikuti |
| `NilaiDiperlukanError` | `LMSError` | menyelesaikan kuis atau tugas tanpa nilai |
| `RepositoriError` | `LMSError` | error `sqlite3` lain yang tidak dikenali (dibungkus dengan `raise ... from`) |


## c. Struktur Basis Data
Basis data: **SQLite** (`data/lms.db`), dibuat oleh `scripts/init_db.py` atau otomatis saat aplikasi pertama kali dijalankan. Foreign key diaktifkan lewat `PRAGMA foreign_keys = ON`.

![ERD Database](docs/diagram/erd-database.png)

| Tabel | Kolom | Keterangan |
|---|---|---|
| `pengguna` | `id` PK, `kode` UNIQUE, `nama`, `email` UNIQUE, `peran` (instruktur/mahasiswa), `keahlian` | Satu tabel untuk dua peran, dibedakan kolom `peran` |
| `course` | `id` PK, `kode` UNIQUE, `judul`, `kapasitas` (> 0), `instruktur_id` FK → `pengguna` | Instruktur tidak dapat dihapus selagi masih mengampu course |
| `modul` | `id` PK, `course_id` FK → `course` (CASCADE), `judul` | Terhapus bersama course |
| `konten` | `id` PK, `modul_id` FK → `modul` (CASCADE), `tipe` (video/kuis/tugas), `judul`, `durasi_menit`, `jumlah_soal`, `deadline`, `nilai_lulus` | Kolom khusus bernilai NULL jika tidak relevan untuk tipenya |
| `pendaftaran` | `id` PK, `course_id` FK (CASCADE), `mahasiswa_id` FK (CASCADE), UNIQUE(`course_id`, `mahasiswa_id`) | Tabel penghubung course dan mahasiswa |
| `progres` | `id` PK, `mahasiswa_id` FK (CASCADE), `konten_id` FK (CASCADE), `status` (belum/selesai/ulang), `nilai` (0-100 atau NULL), UNIQUE(`mahasiswa_id`, `konten_id`) | Progres dicatat per konten |

Seluruh query memakai parameter (`?`), sehingga aman dari SQL injection dan masalah tanda kutip pada data seperti `O'Brien`.

## d. Daftar Fitur dan Tangkapan Layar

| No  | Fitur                          | Keterangan                                                                                                                         |
| --- | ------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Tampilan layar tetap           | Menu samping, panel daftar, dan bilah perintah digambar ulang di posisi yang sama; `1`-`5` pindah menu, `0` keluar                 |
| 2   | Kelola pengguna (CRUD)         | Lihat, tambah, ubah, hapus; peran dan data dipilih dari tabel; validasi email, kode, dan nama; deteksi kode atau email duplikat    |
| 3   | Kelola course (CRUD)           | Lihat, tambah (instruktur dipilih dari daftar), ubah (judul dan kapasitas), hapus; detail course tampil sebagai tabel modul dan konten |
| 4   | Kelola modul dan konten (CRUD) | Tambah, ubah, hapus modul; tambah, ubah, hapus konten video, kuis, dan tugas dengan validasi per tipe                              |
| 5   | Pendaftaran course             | Daftarkan, lihat peserta, batalkan pendaftaran; aturan kapasitas dan pendaftaran ganda                                             |
| 6   | Progres belajar                | Lihat progres, selesaikan konten, reset progres; persentase penyelesaian                                                           |
| 7   | Kemudahan input                | Pilih data dari tabel bernomor tanpa menghafal ID; `0` untuk batal; isian divalidasi langsung dan diulang di tempat; nilai lama menjadi default saat mengubah data; tabel dibagi per 10 baris; konfirmasi `Yakin hapus?` sebelum menghapus |
| 8   | Penanganan kesalahan           | Semua pelanggaran ditampilkan sebagai pesan `Gagal:` berwarna merah dan program tetap berjalan                                     |

### Menu utama
Layar awal: menu samping di kiri, daftar pengguna di kanan, dan bilah perintah di bagian bawah.

![Menu utama](docs/tangkapan_layar/01_menu_utama.svg)

### Kelola pengguna: tambah berhasil, email tidak valid, kode duplikat
Pengguna baru berhasil ditambahkan; email yang salah langsung ditolak di isian yang sama; kode yang sudah dipakai ditolak dengan pesan `Gagal:`.

![Tambah pengguna berhasil](docs/tangkapan_layar/02_pengguna.svg)

![Email tidak valid](docs/tangkapan_layar/02_pengguna_validasi.svg)

![Kode duplikat](docs/tangkapan_layar/02_pengguna_gagal.svg)

### Kelola course: daftar course dan detail (modul serta konten)
Daftar course beserta jumlah peserta dan kapasitas, lalu detail satu course berupa tabel modul dan konten.

![Daftar course](docs/tangkapan_layar/03_course_dan_detail.svg)

![Detail course](docs/tangkapan_layar/03_course_dan_detail_rincian.svg)

### Kelola modul dan konten: tambah, validasi, hapus
Konten video baru ditambahkan; nilai lulus di luar 0-100 ditolak; penghapusan konten meminta konfirmasi lebih dulu.

![Tambah konten](docs/tangkapan_layar/04_modul_dan_konten.svg)

![Validasi nilai lulus](docs/tangkapan_layar/04_modul_dan_konten_validasi.svg)

![Hapus konten](docs/tangkapan_layar/04_modul_dan_konten_hapus.svg)

### Pendaftaran: pendaftaran berhasil dan kapasitas penuh
Mahasiswa berhasil didaftarkan ke course yang masih kosong, sedangkan pendaftaran ke course yang sudah penuh ditolak.

![Pendaftaran berhasil](docs/tangkapan_layar/05_pendaftaran.svg)

![Kapasitas penuh](docs/tangkapan_layar/05_pendaftaran_gagal.svg)

### Progres belajar: menyelesaikan konten dan melihat persentase
Video, kuis (lulus), dan tugas (nilai di bawah batas lulus sehingga berstatus ulang) diselesaikan, lalu progres mahasiswa ditampilkan beserta persentase penyelesaian course.

![Selesaikan konten](docs/tangkapan_layar/06_progres_berhasil.svg)

![Rincian progres](docs/tangkapan_layar/06_progres_berhasil_rincian.svg)

### Progres belajar: nilai tidak valid
Nilai di luar 0-100 ditolak dan isian diminta ulang tanpa mengulang dari awal.

![Nilai tidak valid](docs/tangkapan_layar/07_progres_gagal_nilai_150.svg)

### Ubah dan hapus: ubah course dan data masih dipakai
Judul dan kapasitas course berhasil diubah; instruktur yang masih mengampu course tidak dapat dihapus.

![Ubah course](docs/tangkapan_layar/08_ubah_dan_hapus_diubah.svg)

![Data masih dipakai](docs/tangkapan_layar/08_ubah_dan_hapus_gagal.svg)


## e. Pembagian Tugas Anggota

| Nama Anggota | Pekerjaan                                                                                                                                         | File yang Dikerjakan                                                                                |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| Suartana     | Membuat repository GitHub, struktur folder, dan commit awal; menambahkan Pasek dan Siva sebagai collaborator; me-review dan me-merge pull request | `.gitignore`, `requirements.txt`                                                                    |
|              | Menyusun hierarki custom exception (`LMSError` dan 9 turunannya)                                                                                  | `src/exceptions.py`                                                                                 |
|              | Membuat skema 6 tabel SQLite, koneksi database, dan data contoh                                                                                   | `src/database.py`, `scripts/init_db.py`                                                             |
|              | Membuat `BaseRepository` abstrak: query berparameter dan penerjemah error `sqlite3` menjadi custom exception                                      | `src/repository/base.py`                                                                            |
|              | Membuat modul pengguna: `Pengguna` abstrak, `Instruktur`, `Mahasiswa`, CRUD tabel `pengguna`, dan aturan bisnis pengguna                          | `src/model/pengguna.py`, `src/repository/pengguna_repository.py`, `src/service/pengguna_service.py` |
|              | Merakit repository, service, dan TUI (dependency injection) serta titik masuk program                                                             | `src/main.py`                                                                                       |
|              | Menulis deskripsi aplikasi, instalasi, dan cara menjalankan di README                                                                             | `README.md` (bagian a dan f)                                                                        |
| Pasek        | Membuat konten pembelajaran: `Konten` abstrak, `Video`, `Kuis`, `Tugas`, `DapatDinilaiMixin`, dan factory `Konten.buat()`                         | `src/model/konten.py`                                                                               |
|              | Membuat `Course` dan `Modul` dengan validasi kapasitas dan judul                                                                                  | `src/model/course.py`                                                                               |
|              | Membuat CRUD tabel `course`, `modul`, dan `konten` (memetakan baris database ke subclass yang tepat)                                              | `src/repository/course_repository.py`, `src/repository/konten_repository.py`                        |
|              | Membuat pembuatan course (modul "Pengantar" otomatis dibuat), pengelolaan modul dan konten, serta detail course                                   | `src/service/course_service.py`                                                                     |
|              | Menyusun daftar class beserta relasinya, hierarki exception, dan struktur basis data (diagram dan tabel)                                          | `README.md` (bagian b dan c), `docs/diagram/`                                                       |
| Siva         | Membuat `Progres` dengan validasi nilai serta method `selesaikan()` dan `reset()`                                                                 | `src/model/progres.py`                                                                              |
|              | Membuat CRUD tabel `pendaftaran` dan `progres`, termasuk pembuatan progres otomatis                                                               | `src/repository/pendaftaran_repository.py`, `src/repository/progres_repository.py`                  |
|              | Membuat aturan pendaftaran (kapasitas dan duplikasi) dan perhitungan persentase penyelesaian                                                      | `src/service/belajar_service.py`                                                                    |
|              | Membuat antarmuka `AplikasiTUI`: menu utama berulang, submenu, input, serta tampilan tabel, pohon, dan panel                                      | `src/ui/tui.py`                                                                                     |
|              | Menyusun daftar fitur dan tangkapan layar                                                                                                         | `README.md` (bagian d), `docs/tangkapan_layar/`                                                     |


## f. Cara Instalasi dan Menjalankan Aplikasi
Prasyarat: **Python 3.10 atau lebih baru**. SQLite sudah termasuk di Python (modul `sqlite3`).

```bash
# 1. Ambil kode
git clone https://github.com/suartanagit/mini-lms-tui.git
cd mini-lms-tui

# 2. (Disarankan) buat virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Pasang dependency
pip install -r requirements.txt

# 4. (Opsional) buat database berisi data contoh
python scripts/init_db.py

# 5. Jalankan aplikasi
python src/main.py
```

Catatan:

- Jika `data/lms.db` belum ada, aplikasi membuatnya sendiri beserta data contoh saat pertama dijalankan. Untuk mengulang dari awal, hapus file `data/lms.db`. File database tidak di-commit (lihat `.gitignore`); skema dan data contoh dibuat oleh `scripts/init_db.py`.
- `python scripts/init_db.py --kosong` membuat skema tanpa data contoh.
- Data contoh: 2 instruktur (id 1-2), 3 mahasiswa (id 3-5), course `PBO-01` berkapasitas 2 yang sudah terisi Budi dan Ani, serta course `BD-01`.


### Struktur repository

```text
mini-lms-tui/
 ├── README.md
 ├── requirements.txt
 ├── .gitignore
 ├── data/                      (berisi lms.db dibuat otomatis, tidak di-commit)
 ├── docs/
 │    ├── diagram/              (diagram drawio dengan format .png editable) 
 │    └── tangkapan_layar/      (PNG tangkapan layar)
 ├── scripts/
 │    └── init_db.py
 └── src/
      ├── main.py               
      ├── database.py
      ├── exceptions.py
      ├── model/                (pengguna, konten, course, progres)
      ├── repository/           (base dan satu repository per tabel)
      ├── service/              (pengguna, course, belajar)
      └── ui/tui.py
```

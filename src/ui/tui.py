import os
import sys
from datetime import datetime

from rich import box
from rich.console import Console, Group
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from exceptions import DataTidakValidError, LMSError
from model.pengguna import Instruktur, Pengguna

PER_HALAMAN = 10
KOTAK = box.ROUNDED          # ganti ke box.SQUARE jika terminal lama menampilkan sudut aneh

try:                         # pastikan garis dan huruf tampil benar di Windows
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass
if os.name == "nt":          # mengaktifkan kode warna di CMD / PowerShell Windows 10
    os.system("")

# Warna tombol pada panel perintah (16 warna standar agar aman di CMD lama).
KUNCI = "bold black on bright_cyan"
LABEL = "bold bright_white on blue"
KUNCI_BAHAYA = "bold bright_white on red"
KUNCI_OK = "bold black on bright_green"
KUNCI_NETRAL = "bold black on bright_yellow"
BAHAYA = ("hapus", "batalkan", "reset")
NETRAL = ("batal", "keluar", "kembali", "tidak")
MENU = ("Pengguna", "Course", "Modul & Konten", "Pendaftaran", "Progres")


class Batal(Exception):
    """Pengguna membatalkan aksi yang sedang diisi."""


class AplikasiTUI:
    """Lapisan tampilan. Layar digambar ulang di posisi yang sama setiap kali ada input."""

    def __init__(self, pengguna_service, course_service, belajar_service, console=None):
        self._pengguna = pengguna_service
        self._course = course_service
        self._belajar = belajar_service
        self.console = console or Console()
        self._menu = 0
        self._halaman = 0
        self._pesan = ""
        self._isian = []

    # ------------------------------------------------------------ tampilan
    def _tabel(self, kolom, baris, halaman):
        total = max(1, (len(baris) - 1) // PER_HALAMAN + 1)
        halaman = min(max(halaman, 0), total - 1)
        tabel = Table(expand=True, box=KOTAK, header_style="bold cyan", border_style="bright_black")
        tabel.add_column("No", width=4, justify="right")
        for nama in kolom:
            tabel.add_column(nama, overflow="fold")
        awal = halaman * PER_HALAMAN
        for no, isi in enumerate(baris[awal:awal + PER_HALAMAN], awal + 1):
            tabel.add_row(str(no), *(escape(str(x)) for x in isi))
        info = f"[dim]Halaman {halaman + 1}/{total}" + ("  (< sebelumnya, > berikutnya)" if total > 1 else "") + "[/]"
        return Group(tabel, info if baris else "[yellow]Belum ada data.[/]"), halaman

    def _hapus_layar(self):
        if self.console.is_terminal and os.name == "nt":
            os.system("cls")
        else:
            self.console.clear()
            self.console.file.write("\x1b[H\x1b[J")   # pindah ke kiri-atas dan hapus sisa layar
            self.console.file.flush()

    @staticmethod
    def _warna_kunci(nama):
        kecil = nama.lower()
        if kecil.startswith(BAHAYA):
            return KUNCI_BAHAYA
        if kecil.startswith(NETRAL):
            return KUNCI_NETRAL
        return KUNCI_OK if kecil == "ya" else KUNCI

    def _bilah(self, aksi, navigasi):
        """Panel perintah: semua perintah dalam satu deret yang memanjang; turun baris jika tidak muat."""
        lebar = max(30, self.console.width - 4)
        baris, kini, panjang = [], Text(), 0
        for kunci, nama in [*aksi, *navigasi]:
            lebar_item = len(kunci) + len(nama) + 6
            if panjang and panjang + lebar_item > lebar:
                baris.append(kini)
                kini, panjang = Text(), 0
            kini.append(f" {kunci} ", self._warna_kunci(nama))
            kini.append(f" {nama} ", LABEL)
            kini.append("  ")
            panjang += lebar_item
        baris.append(kini)
        return Panel(Group(*baris), title="[bold]Perintah[/]", title_align="left",
                     border_style="bright_black", box=KOTAK)

    def _layar(self, judul, isi, aksi, navigasi=()):
        self._hapus_layar()
        self.console.print(Panel(f"[bold cyan]Mini LMS[/]  [dim]|[/]  {MENU[self._menu]}  [dim]>[/]  {escape(judul)}",
                                 border_style="cyan", box=KOTAK))
        samping = "\n".join(
            f"[bold cyan]> {i + 1} {escape(n)}[/]" if i == self._menu else f"  {i + 1} {escape(n)}"
            for i, n in enumerate(MENU))
        kerangka = Table.grid(expand=True, padding=(0, 1))
        kerangka.add_column(width=24)
        kerangka.add_column(ratio=1)
        kerangka.add_row(Panel(samping + "\n\n  0 Keluar", title="Menu", border_style="bright_black", box=KOTAK),
                         Panel(isi, title=f"[bold cyan]{escape(judul)}[/]", title_align="left",
                               border_style="bright_black", box=KOTAK))
        self.console.print(kerangka)
        if self._pesan:
            self.console.print(Panel(self._pesan, border_style="bright_black", box=KOTAK))
        self.console.print(self._bilah(aksi, navigasi))

    def _input(self, label):
        return self.console.input(f"[bold]{escape(label)}:[/] ").strip()

    def _peringatan(self, teks):
        self._pesan = f"[yellow]{escape(teks)}[/]"

    # ------------------------------------------------------------ input
    def _pilih(self, judul, kolom, daftar, baris):
        """Menampilkan daftar bernomor dan mengembalikan objek yang dipilih."""
        if not daftar:
            raise Batal(f"{judul}: belum ada data.")
        halaman = 0
        while True:
            isi, halaman = self._tabel(kolom, [baris(x) for x in daftar], halaman)
            self._layar(judul, isi, [("Nomor", "Pilih lalu Enter")], [("< >", "Halaman"), ("0", "Batal")])
            teks = self._input("Nomor")
            self._pesan = ""
            if teks == "0":
                raise Batal
            if teks in ("<", ">"):
                halaman += 1 if teks == ">" else -1
            elif teks.isdecimal() and 1 <= int(teks) <= len(daftar):
                return daftar[int(teks) - 1]
            else:
                self._peringatan("Nomor tidak ada di daftar.")

    def _isi(self, label, cek=None, lama=None, wajib=True, batal="0"):
        """Satu isian form. Diulang sampai valid; Enter memakai nilai lama."""
        while True:
            terisi = "\n".join(f"[dim]{escape(a)}:[/] {escape(b)}" for a, b in self._isian)
            self._layar("Form", terisi or "[dim]Isi data berikut.[/]",
                        [("Enter", f"Tetap '{lama}'")] if lama is not None else [], [(batal, "Batal")])
            teks = self._input(label)
            self._pesan = ""
            if teks.lower() == batal:
                raise Batal
            if not teks and (lama is not None or not wajib):
                self._isian.append((label, "-" if lama is None else str(lama)))
                return None
            if not teks:
                self._peringatan(f"{label} wajib diisi.")
                continue
            try:
                nilai = cek(teks) if cek else teks
            except ValueError as e:   # DataTidakValidError juga turunan ValueError
                self._peringatan(str(e))
                continue
            self._isian.append((label, teks))
            return nilai

    def _bulat(self, minimum, maksimum=None):
        def cek(teks):
            batas = f"harus bilangan bulat minimal {minimum}" if maksimum is None else \
                f"harus bilangan bulat {minimum}-{maksimum}"
            if not teks.isdecimal() or int(teks) < minimum or (maksimum is not None and int(teks) > maksimum):
                raise DataTidakValidError("angka", teks, batas)
            return int(teks)
        return cek

    def _yakin(self, pertanyaan):
        while True:
            self._layar("Konfirmasi", f"[yellow]{escape(pertanyaan)}[/]", [("y", "Ya"), ("n", "Tidak")])
            jawab = self._input(f"{pertanyaan} [y/n]").lower()
            if jawab == "y":
                return
            if jawab == "n":
                raise Batal

    # ------------------------------------------------------------ pemilih
    def _pilih_pengguna(self, judul, peran=None, daftar=None):
        if daftar is None:
            daftar = self._pengguna.daftar(peran)
        return self._pilih(judul, ("Kode", "Nama", "Email"), daftar, lambda p: (p.kode, p.nama, p.email))

    def _pilih_course(self):
        return self._pilih("Pilih course", ("Kode", "Judul", "Peserta"), self._course.daftar_course(),
                           lambda c: (c.kode, c.judul, f"{c.jumlah_peserta}/{c.kapasitas}"))

    def _moduls(self, course_id=None):
        return [(c, m) for c in self._course.daftar_course() if course_id in (None, c.id)
                for m in self._course.detail_course(c.id)[0].daftar_modul]

    def _pilih_modul(self):
        return self._pilih("Pilih modul", ("Course", "Modul"), self._moduls(),
                           lambda x: (x[0].kode, x[1].judul))[1]

    def _pilih_konten(self, course_id=None):
        daftar = [(c, m, k) for c, m in self._moduls(course_id) for k in m.daftar_konten]
        return self._pilih("Pilih konten", ("Course", "Modul", "Konten"), daftar,
                           lambda x: (x[0].kode, x[1].judul, x[2]))[2]

    def _pilih_peserta(self):
        course = self._pilih_course()
        peserta = self._belajar.daftar_peserta(course.id)[1]
        return course, self._pilih_pengguna("Pilih mahasiswa", daftar=peserta)

    # ------------------------------------------------------------ pengguna
    def tambah_pengguna(self):
        peran = self._pilih("Pilih peran", ("Peran",), ["instruktur", "mahasiswa"], lambda x: (x,))
        kode = self._isi("Kode (NIM/ID)")
        nama = self._isi("Nama")
        email = self._isi("Email", self._email)
        keahlian = (self._isi("Keahlian", wajib=False) or "") if peran == "instruktur" else ""
        p = self._pengguna.tambah(peran, kode, nama, email, keahlian)
        return f"Pengguna {p.nama} ditambahkan."

    @staticmethod
    def _email(teks):
        if not Pengguna.validasi_email(teks):
            raise DataTidakValidError("email", teks, "format email tidak valid")
        return teks

    def ubah_pengguna(self):
        p = self._pilih_pengguna("Pilih pengguna")
        nama = self._isi("Nama", lama=p.nama)
        email = self._isi("Email", self._email, lama=p.email)
        keahlian = self._isi("Keahlian", lama=p.keahlian) if isinstance(p, Instruktur) else None
        self._pengguna.ubah(p.id, nama, email, keahlian)
        return "Data pengguna diperbarui."

    def hapus_pengguna(self):
        p = self._pilih_pengguna("Pilih pengguna")
        self._yakin("Yakin hapus?")
        self._pengguna.hapus(p.id)
        return "Pengguna dihapus."

    # ------------------------------------------------------------ course
    def tambah_course(self):
        instruktur = self._pilih_pengguna("Pilih instruktur", "instruktur")
        kode = self._isi("Kode course")
        judul = self._isi("Judul course")
        kapasitas = self._isi("Kapasitas", self._bulat(1))
        c = self._course.buat_course(instruktur.id, kode, judul, kapasitas)
        return f"Course {c.kode} dibuat beserta modul 'Pengantar'."

    def ubah_course(self):
        c = self._pilih_course()
        judul = self._isi("Judul", lama=c.judul)
        kapasitas = self._isi("Kapasitas", self._bulat(1), lama=c.kapasitas)
        self._course.ubah_course(c.id, judul, kapasitas)
        return "Course diperbarui."

    def hapus_course(self):
        c = self._pilih_course()
        self._yakin("Menghapus course juga menghapus modul, konten, dan pendaftarannya. Yakin?")
        self._course.hapus_course(c.id)
        return "Course dihapus."

    def detail_course(self):
        c = self._pilih_course()
        instruktur = self._course.detail_course(c.id)[1]
        baris = [(m.judul, k) for _, m in self._moduls(c.id) for k in (m.daftar_konten or ["-"])]
        self._lihat(f"{c.kode} (pengampu: {instruktur.nama})", ("Modul", "Konten"), baris)

    def _lihat(self, judul, kolom, baris, catatan=""):
        halaman = 0
        while True:
            isi, halaman = self._tabel(kolom, baris, halaman)
            self._layar(judul, Group(isi, escape(catatan)), [("Enter", "Kembali")], [("< >", "Halaman")])
            teks = self._input("Pilihan")
            if teks not in ("<", ">"):
                return
            halaman += 1 if teks == ">" else -1

    # ------------------------------------------------------------ modul & konten
    def tambah_modul(self):
        course = self._pilih_course()
        self._course.tambah_modul(course.id, self._isi("Judul modul"))
        return "Modul ditambahkan."

    def ubah_modul(self):
        m = self._pilih_modul()
        judul = self._isi("Judul modul", lama=m.judul)
        if judul:
            self._course.ubah_modul(m.id, judul)
        return "Modul diperbarui."

    def hapus_modul(self):
        m = self._pilih_modul()
        self._yakin("Menghapus modul juga menghapus kontennya. Yakin?")
        self._course.hapus_modul(m.id)
        return "Modul dihapus."

    def _spesifik(self, tipe, konten=None):
        def isi(label, field, cek):
            lama = getattr(konten, field) if konten else None
            return {field: self._isi(label, cek, lama=lama, batal="x" if field == "nilai_lulus" else "0")}

        if tipe == "video":
            return isi("Durasi (menit)", "durasi_menit", self._bulat(1))
        if tipe == "kuis":
            data = isi("Jumlah soal", "jumlah_soal", self._bulat(1))
        else:
            data = isi("Deadline (YYYY-MM-DD)", "deadline", self._tanggal)
        return {**data, **isi("Nilai lulus (0-100)", "nilai_lulus", self._bulat(0, 100))}

    @staticmethod
    def _tanggal(teks):
        try:
            datetime.strptime(teks, "%Y-%m-%d")
        except ValueError:
            raise DataTidakValidError("deadline", teks, "gunakan format YYYY-MM-DD") from None
        return teks

    def tambah_konten(self):
        modul = self._pilih_modul()
        tipe = self._pilih("Pilih tipe konten", ("Tipe",), ["video", "kuis", "tugas"], lambda x: (x,))
        judul = self._isi("Judul konten")
        self._course.tambah_konten(modul.id, tipe, judul, **self._spesifik(tipe))
        return "Konten ditambahkan."

    def ubah_konten(self):
        k = self._pilih_konten()
        judul = self._isi("Judul konten", lama=k.judul)
        self._course.ubah_konten(k.id, judul, **self._spesifik(k.tipe, k))
        return "Konten diperbarui."

    def hapus_konten(self):
        k = self._pilih_konten()
        self._yakin("Yakin hapus?")
        self._course.hapus_konten(k.id)
        return "Konten dihapus."

    # ------------------------------------------------------------ pendaftaran
    def daftarkan(self):
        course = self._pilih_course()
        mahasiswa = self._pilih_pengguna("Pilih mahasiswa", "mahasiswa")
        self._belajar.daftar_course(course.id, mahasiswa.id)
        return f"{mahasiswa.nama} terdaftar di {course.kode}."

    def lihat_peserta(self):
        course = self._pilih_course()
        peserta = self._belajar.daftar_peserta(course.id)[1]
        self._lihat(f"Peserta {course.kode}", ("Kode", "Nama", "Email"), [(p.kode, p.nama, p.email) for p in peserta])

    def batalkan(self):
        course, mahasiswa = self._pilih_peserta()
        self._yakin("Progres mahasiswa di course ini ikut dihapus. Yakin?")
        self._belajar.batalkan_pendaftaran(course.id, mahasiswa.id)
        return "Pendaftaran dibatalkan."

    # ------------------------------------------------------------ progres
    def lihat_progres(self):
        course, m = self._pilih_peserta()
        _, _, daftar, persen = self._belajar.lihat_progres(m.id, course.id)
        baris = [(p.konten.tipe, p.konten.judul, p.status, "-" if p.nilai is None else p.nilai) for p in daftar]
        self._lihat(f"{m.nama} di {course.kode}", ("Tipe", "Judul", "Status", "Nilai"), baris,
                    f"Penyelesaian course: {persen:.1f}%")

    def selesaikan(self):
        course, m = self._pilih_peserta()
        k = self._pilih_konten(course.id)
        nilai = self._isi("Nilai (0-100)", self._bulat(0, 100), batal="x") if k.dapat_dinilai else None
        p = self._belajar.selesaikan_konten(m.id, k.id, nilai)
        return str(p)

    def reset_progres(self):
        course, m = self._pilih_peserta()
        k = self._pilih_konten(course.id)
        self._belajar.reset_progres(m.id, k.id)
        return "Progres direset."

    # ------------------------------------------------------------ layar utama
    def _halaman_menu(self):
        """Kolom, baris, dan perintah untuk menu yang sedang aktif."""
        if self._menu == 0:
            kolom = ("Kode", "Nama", "Email", "Peran")
            baris = [(p.kode, p.nama, p.email, p.peran()) for p in self._pengguna.daftar()]
            aksi = {"t": ("Tambah", self.tambah_pengguna), "u": ("Ubah", self.ubah_pengguna),
                    "h": ("Hapus", self.hapus_pengguna)}
        elif self._menu == 2:
            kolom = ("Course", "Modul", "Konten")
            baris = [(c.kode, m.judul, k) for c, m in self._moduls() for k in (m.daftar_konten or ["-"])]
            aksi = {"a": ("Tambah modul", self.tambah_modul), "b": ("Ubah modul", self.ubah_modul),
                    "c": ("Hapus modul", self.hapus_modul), "t": ("Tambah konten", self.tambah_konten),
                    "u": ("Ubah konten", self.ubah_konten), "h": ("Hapus konten", self.hapus_konten)}
        else:
            kolom = ("Kode", "Judul", "Peserta")
            baris = [(c.kode, c.judul, f"{c.jumlah_peserta}/{c.kapasitas}") for c in self._course.daftar_course()]
            aksi = {
                1: {"t": ("Tambah", self.tambah_course), "u": ("Ubah", self.ubah_course),
                    "h": ("Hapus", self.hapus_course), "d": ("Detail", self.detail_course)},
                3: {"t": ("Daftarkan", self.daftarkan), "l": ("Lihat peserta", self.lihat_peserta),
                    "h": ("Batalkan", self.batalkan)},
                4: {"l": ("Lihat progres", self.lihat_progres), "s": ("Selesaikan konten", self.selesaikan),
                    "r": ("Reset progres", self.reset_progres)},
            }[self._menu]
        return kolom, baris, aksi

    def jalankan(self):
        while True:
            try:
                kolom, baris, aksi = self._halaman_menu()
                isi, self._halaman = self._tabel(kolom, baris, self._halaman)
                perintah = [(k, nama) for k, (nama, _) in aksi.items()]
                self._layar("Daftar", isi, perintah, [("1-5", "Pindah menu"), ("< >", "Halaman"), ("0", "Keluar")])
                pilihan = self._input("Pilihan").lower()
                self._pesan = ""
                if pilihan == "0":
                    break
                if pilihan in ("1", "2", "3", "4", "5"):
                    self._menu, self._halaman = int(pilihan) - 1, 0
                elif pilihan in ("<", ">"):
                    self._halaman += 1 if pilihan == ">" else -1
                elif pilihan in aksi:
                    self._isian = []
                    hasil = aksi[pilihan][1]()
                    if hasil:
                        self._pesan = f"[green]Berhasil: {escape(hasil)}[/]"
                else:
                    self._peringatan("Pilihan tidak dikenal.")
            except Batal as e:
                self._peringatan(str(e) or "Dibatalkan.")
            except LMSError as e:
                self._pesan = f"[red]Gagal: {escape(str(e))}[/]"
        self._hapus_layar()
        self.console.print("Terima kasih, sampai jumpa.")

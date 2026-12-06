from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table
from rich.tree import Tree

from exceptions import DataTidakValidError, LMSError
from model.pengguna import Instruktur


class AplikasiTUI:
    """Lapisan tampilan. Hanya lapisan ini yang memanggil console.print / input."""

    def __init__(self, pengguna_service, course_service, belajar_service, console=None):
        self._pengguna = pengguna_service
        self._course = course_service
        self._belajar = belajar_service
        self.console = console or Console()

    # ------------------------------------------------------------ kerangka menu
    def _tampil_menu(self, judul, opsi, label_keluar):
        baris = [f"[bold cyan]{k}[/]  {nama}" for k, (nama, _) in opsi.items()]
        baris.append(f"[bold cyan]0[/]  {label_keluar}")
        self.console.print(Panel("\n".join(baris), title=f"[bold]{judul}[/]", expand=False))
        return Prompt.ask("Pilih menu", choices=[*opsi, "0"], console=self.console)

    def _submenu(self, judul, opsi):
        while True:
            pilihan = self._tampil_menu(judul, opsi, "Kembali")
            if pilihan == "0":
                return
            self._aman(opsi[pilihan][1])

    def _aman(self, aksi):
        try:
            aksi()
        except LMSError as e:
            self.console.print(f"[bold red]Gagal:[/] {escape(str(e))}")

    def jalankan(self):
        opsi = {
            "1": ("Kelola Pengguna", self.menu_pengguna),
            "2": ("Kelola Course", self.menu_course),
            "3": ("Kelola Modul & Konten", self.menu_konten),
            "4": ("Pendaftaran Course", self.menu_pendaftaran),
            "5": ("Progres Belajar", self.menu_progres),
        }
        self.console.print("[bold green]Selamat datang di Mini LMS[/]")
        while True:
            pilihan = self._tampil_menu("MINI LMS - MENU UTAMA", opsi, "Keluar")
            if pilihan == "0":
                self.console.print("Terima kasih, sampai jumpa.")
                return
            opsi[pilihan][1]()

    # ------------------------------------------------------------ helper input
    def _teks(self, label, wajib=True):
        if wajib:
            return Prompt.ask(label, console=self.console)
        return Prompt.ask(f"{label} (kosongkan jika tidak diubah)", default="", show_default=False, console=self.console)

    def _angka(self, label, field, wajib=False):
        teks = self._teks(label, wajib=wajib).strip()
        if not teks:
            return None
        try:
            return int(teks)
        except ValueError as e:
            raise DataTidakValidError(field, teks, "harus berupa bilangan bulat") from e

    def _id(self, label):
        return IntPrompt.ask(label, console=self.console)

    def _spesifik(self, tipe, wajib):
        if tipe == "video":
            return {"durasi_menit": self._angka("Durasi (menit)", "durasi_menit", wajib)}
        if tipe == "kuis":
            return {"jumlah_soal": self._angka("Jumlah soal", "jumlah_soal", wajib),
                    "nilai_lulus": self._angka("Nilai lulus (0-100)", "nilai_lulus", wajib)}
        return {"deadline": self._teks("Deadline (YYYY-MM-DD)", wajib) or None,
                "nilai_lulus": self._angka("Nilai lulus (0-100)", "nilai_lulus", wajib)}

    def _sukses(self, pesan):
        self.console.print(f"[bold green]Berhasil:[/] {escape(str(pesan))}")

    # ------------------------------------------------------------ pengguna
    def menu_pengguna(self):
        self._submenu("KELOLA PENGGUNA", {
            "1": ("Lihat semua pengguna", self.lihat_pengguna),
            "2": ("Tambah pengguna", self.tambah_pengguna),
            "3": ("Ubah pengguna", self.ubah_pengguna),
            "4": ("Hapus pengguna", self.hapus_pengguna),
        })

    def _tabel_pengguna(self, daftar, judul="Daftar Pengguna"):
        tabel = Table(title=judul)
        for kolom in ("ID", "Kode", "Nama", "Email", "Peran", "Keahlian"):
            tabel.add_column(kolom)
        for p in daftar:
            tabel.add_row(str(p.id), escape(p.kode), escape(p.nama), escape(p.email), p.peran(),
                          escape(p.keahlian) if isinstance(p, Instruktur) else "-")
        self.console.print(tabel)

    def lihat_pengguna(self):
        self._tabel_pengguna(self._pengguna.daftar())

    def tambah_pengguna(self):
        peran = Prompt.ask("Peran", choices=["instruktur", "mahasiswa"], console=self.console)
        kode = self._teks("Kode (NIM/ID)")
        nama = self._teks("Nama")
        email = self._teks("Email")
        keahlian = self._teks("Keahlian", wajib=False) if peran == "instruktur" else ""
        p = self._pengguna.tambah(peran, kode, nama, email, keahlian)
        self._sukses(f"pengguna {p.nama} ditambahkan dengan id {p.id}")

    def ubah_pengguna(self):
        id_ = self._id("ID pengguna")
        p = self._pengguna.ubah(id_, self._teks("Nama baru", False), self._teks("Email baru", False),
                                self._teks("Keahlian baru (instruktur)", False))
        self._sukses(f"pengguna {p.nama} diperbarui")

    def hapus_pengguna(self):
        id_ = self._id("ID pengguna")
        if Confirm.ask("Yakin hapus?", console=self.console):
            self._pengguna.hapus(id_)
            self._sukses(f"pengguna {id_} dihapus")

    # ------------------------------------------------------------ course
    def menu_course(self):
        self._submenu("KELOLA COURSE", {
            "1": ("Lihat semua course", self.lihat_course),
            "2": ("Tambah course", self.tambah_course),
            "3": ("Ubah course", self.ubah_course),
            "4": ("Hapus course", self.hapus_course),
            "5": ("Lihat detail course (modul & konten)", self.detail_course),
        })

    def lihat_course(self):
        tabel = Table(title="Daftar Course")
        for kolom in ("ID", "Kode", "Judul", "Peserta", "Instruktur (id)"):
            tabel.add_column(kolom)
        for c in self._course.daftar_course():
            tabel.add_row(str(c.id), escape(c.kode), escape(c.judul), f"{c.jumlah_peserta}/{c.kapasitas}", str(c.instruktur_id))
        self.console.print(tabel)

    def tambah_course(self):
        instruktur_id = self._id("ID instruktur")
        kode = self._teks("Kode course")
        judul = self._teks("Judul course")
        kapasitas = self._angka("Kapasitas", "kapasitas", wajib=True)
        c = self._course.buat_course(instruktur_id, kode, judul, kapasitas)
        self._sukses(f"course {c.kode} dibuat dengan id {c.id} (modul 'Pengantar' otomatis dibuat)")

    def ubah_course(self):
        id_ = self._id("ID course")
        c = self._course.ubah_course(id_, self._teks("Judul baru", False), self._angka("Kapasitas baru", "kapasitas"))
        self._sukses(f"course {c.kode} diperbarui")

    def hapus_course(self):
        id_ = self._id("ID course")
        if Confirm.ask("Menghapus course juga menghapus modul, konten, dan pendaftarannya. Yakin?", console=self.console):
            self._course.hapus_course(id_)
            self._sukses(f"course {id_} dihapus")

    def detail_course(self):
        course, instruktur = self._course.detail_course(self._id("ID course"))
        pohon = Tree(f"[bold]{escape(str(course))}[/]  (pengampu: {escape(instruktur.nama)})")
        for modul in course.daftar_modul:
            cabang = pohon.add(f"[cyan]Modul {modul.id}: {escape(modul.judul)}[/]")
            for konten in modul.daftar_konten:
                cabang.add(f"({konten.id}) {escape(str(konten))}")      # __str__ memanggil deskripsi() milik subclass
        self.console.print(pohon)

    # ------------------------------------------------------------ modul & konten
    def menu_konten(self):
        self._submenu("KELOLA MODUL & KONTEN", {
            "1": ("Tambah modul", self.tambah_modul),
            "2": ("Ubah modul", self.ubah_modul),
            "3": ("Hapus modul", self.hapus_modul),
            "4": ("Tambah konten (video/kuis/tugas)", self.tambah_konten),
            "5": ("Ubah konten", self.ubah_konten),
            "6": ("Hapus konten", self.hapus_konten),
        })

    def tambah_modul(self):
        m = self._course.tambah_modul(self._id("ID course"), self._teks("Judul modul"))
        self._sukses(f"modul '{m.judul}' ditambahkan dengan id {m.id}")

    def ubah_modul(self):
        m = self._course.ubah_modul(self._id("ID modul"), self._teks("Judul baru"))
        self._sukses(f"modul diubah menjadi '{m.judul}'")

    def hapus_modul(self):
        id_ = self._id("ID modul")
        if Confirm.ask("Menghapus modul juga menghapus kontennya. Yakin?", console=self.console):
            self._course.hapus_modul(id_)
            self._sukses(f"modul {id_} dihapus")

    def tambah_konten(self):
        modul_id = self._id("ID modul")
        tipe = Prompt.ask("Tipe konten", choices=["video", "kuis", "tugas"], console=self.console)
        judul = self._teks("Judul konten")
        k = self._course.tambah_konten(modul_id, tipe, judul, **self._spesifik(tipe, wajib=True))
        self._sukses(f"konten {k} ditambahkan dengan id {k.id}")

    def ubah_konten(self):
        konten = self._course.ambil_konten(self._id("ID konten"))
        judul = self._teks("Judul baru", False)
        k = self._course.ubah_konten(konten.id, judul, **self._spesifik(konten.tipe, wajib=False))
        self._sukses(f"konten diperbarui: {k}")

    def hapus_konten(self):
        id_ = self._id("ID konten")
        if Confirm.ask("Yakin hapus?", console=self.console):
            self._course.hapus_konten(id_)
            self._sukses(f"konten {id_} dihapus")

    # ------------------------------------------------------------ pendaftaran
    def menu_pendaftaran(self):
        self._submenu("PENDAFTARAN COURSE", {
            "1": ("Daftarkan mahasiswa ke course", self.daftar_course),
            "2": ("Lihat peserta course", self.lihat_peserta),
            "3": ("Batalkan pendaftaran", self.batalkan_pendaftaran),
        })

    def daftar_course(self):
        course_id = self._id("ID course")
        mahasiswa, course = self._belajar.daftar_course(course_id, self._id("ID mahasiswa"))
        self._sukses(f"{mahasiswa.nama} terdaftar di course {course.kode}")

    def lihat_peserta(self):
        course, peserta = self._belajar.daftar_peserta(self._id("ID course"))
        self._tabel_pengguna(peserta, escape(f"Peserta {course}"))

    def batalkan_pendaftaran(self):
        course_id = self._id("ID course")
        mahasiswa_id = self._id("ID mahasiswa")
        if Confirm.ask("Progres mahasiswa di course ini ikut dihapus. Yakin?", console=self.console):
            self._belajar.batalkan_pendaftaran(course_id, mahasiswa_id)
            self._sukses("pendaftaran dibatalkan")            

    # ------------------------------------------------------------ progres
    def menu_progres(self):
        self._submenu("PROGRES BELAJAR", {
            "1": ("Lihat progres mahasiswa di course", self.lihat_progres),
            "2": ("Selesaikan konten", self.selesaikan_konten),
            "3": ("Reset progres konten", self.reset_progres),
        })

    def lihat_progres(self):
        mahasiswa_id = self._id("ID mahasiswa")
        mahasiswa, course, daftar, persen = self._belajar.lihat_progres(mahasiswa_id, self._id("ID course"))
        tabel = Table(title=escape(f"Progres {mahasiswa.nama} di {course.kode}"))
        for kolom in ("ID Konten", "Tipe", "Judul", "Status", "Nilai"):
            tabel.add_column(kolom)
        for p in daftar:
            tabel.add_row(str(p.konten.id), p.konten.tipe, escape(p.konten.judul), p.status,
                          "-" if p.nilai is None else str(p.nilai))
        self.console.print(tabel)
        self.console.print(f"Penyelesaian course: [bold]{persen:.1f}%[/]")

    def selesaikan_konten(self):
        mahasiswa_id = self._id("ID mahasiswa")
        konten_id = self._id("ID konten")
        nilai = self._angka("Nilai 0-100 (kosongkan untuk video)", "nilai")
        p = self._belajar.selesaikan_konten(mahasiswa_id, konten_id, nilai)
        self._sukses(f"{p}")

    def reset_progres(self):
        mahasiswa_id = self._id("ID mahasiswa")
        p = self._belajar.reset_progres(mahasiswa_id, self._id("ID konten"))
        self._sukses(f"progres direset: {p}")
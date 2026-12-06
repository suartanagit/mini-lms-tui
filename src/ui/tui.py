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
        opsi = {}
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
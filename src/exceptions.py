class LMSError(Exception):
    """Base exception untuk seluruh kesalahan aplikasi Mini LMS."""


class DataTidakValidError(LMSError, ValueError):
    """Data tidak memenuhi aturan validasi."""

    def __init__(self, field, nilai, alasan):
        self.field = field
        self.nilai = nilai
        self.alasan = alasan
        super().__init__(f"{field} tidak valid ({nilai!r}): {alasan}")


class DataTidakDitemukanError(LMSError):
    """Data yang dicari tidak ada di database."""

    def __init__(self, entitas, identitas):
        self.entitas = entitas
        self.identitas = identitas
        super().__init__(f"{entitas} dengan id {identitas!r} tidak ditemukan")


class DataDuplikatError(LMSError):
    """Data dengan nilai unik yang sama sudah ada."""

    def __init__(self, entitas, field):
        self.entitas = entitas
        self.field = field
        super().__init__(f"{entitas}: {field} sudah dipakai data lain")


class DataMasihDipakaiError(LMSError):
    """Data tidak dapat dihapus karena masih dirujuk data lain."""

    def __init__(self, entitas):
        self.entitas = entitas
        super().__init__(f"{entitas} masih dipakai oleh data lain sehingga tidak dapat dihapus")


class KapasitasPenuhError(LMSError):
    """Course sudah mencapai kapasitas maksimal peserta."""

    def __init__(self, kode_course, kapasitas):
        self.kode_course = kode_course
        self.kapasitas = kapasitas
        super().__init__(f"Course {kode_course} penuh (kapasitas {kapasitas} peserta)")


class SudahTerdaftarError(LMSError):
    """Mahasiswa sudah terdaftar di course yang sama."""

    def __init__(self, kode_course, kode_mahasiswa):
        self.kode_course = kode_course
        self.kode_mahasiswa = kode_mahasiswa
        super().__init__(f"Mahasiswa {kode_mahasiswa} sudah terdaftar di course {kode_course}")


class BelumTerdaftarError(LMSError):
    """Mahasiswa belum terdaftar di course yang dituju."""

    def __init__(self, kode_course, kode_mahasiswa):
        self.kode_course = kode_course
        self.kode_mahasiswa = kode_mahasiswa
        super().__init__(f"Mahasiswa {kode_mahasiswa} belum terdaftar di course {kode_course}")


class NilaiDiperlukanError(LMSError):
    """Kuis/tugas diselesaikan tanpa nilai."""

    def __init__(self, judul_konten):
        self.judul_konten = judul_konten
        super().__init__(f"Konten '{judul_konten}' memerlukan nilai untuk diselesaikan")


class RepositoriError(LMSError):
    """Kesalahan database yang tidak dikenali (pembungkus sqlite3.Error)."""

    def __init__(self, operasi, detail):
        self.operasi = operasi
        self.detail = detail
        super().__init__(f"Kesalahan database pada operasi {operasi}: {detail}")
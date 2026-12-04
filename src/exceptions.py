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
from database import Database
from repository.course_repository import CourseRepository, ModulRepository
from repository.konten_repository import KontenRepository
from repository.pendaftaran_repository import PendaftaranRepository
from repository.pengguna_repository import PenggunaRepository
from repository.progres_repository import ProgresRepository
from service.belajar_service import BelajarService
from service.course_service import CourseService
from service.pengguna_service import PenggunaService
from ui.tui import AplikasiTUI


def buat_aplikasi(db, console=None):
    """Merangkai repository -> service -> TUI (dependency injection manual)."""
    pengguna_repo = PenggunaRepository(db)
    course_repo = CourseRepository(db)
    modul_repo = ModulRepository(db)
    konten_repo = KontenRepository(db)
    pendaftaran_repo = PendaftaranRepository(db)
    progres_repo = ProgresRepository(db)
    return AplikasiTUI(
        PenggunaService(pengguna_repo),
        CourseService(course_repo, modul_repo, konten_repo, pengguna_repo),
        BelajarService(pendaftaran_repo, progres_repo, course_repo, modul_repo, konten_repo, pengguna_repo),
        console,
    )


if __name__ == "__main__":
    db = Database()
    if not db.sudah_ada():
        db.inisialisasi(data_contoh=True)
        print(f"Database baru dibuat di {db.path} lengkap dengan data contoh.")
    try:
        buat_aplikasi(db).jalankan()
    except (KeyboardInterrupt, EOFError):
        print("\nAplikasi dihentikan.")
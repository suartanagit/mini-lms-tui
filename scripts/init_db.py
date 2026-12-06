"""Membuat skema database dan data contoh.

Pemakaian:  python scripts/init_db.py          -> skema + data contoh
            python scripts/init_db.py --kosong -> hanya skema
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from database import Database  # noqa: E402

if __name__ == "__main__":
    db = Database()
    if db.sudah_ada():
        print(f"Database sudah ada di {db.path}. Hapus file tersebut jika ingin membuat ulang.")
    else:
        db.inisialisasi(data_contoh="--kosong" not in sys.argv)
        print(f"Database dibuat di {db.path}")
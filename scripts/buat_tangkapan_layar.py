"""Menjalankan aplikasi secara terskrip dan menyimpan tampilan terminalnya sebagai SVG.

Setiap sesi memakai database sementara berisi data contoh, sehingga hasilnya selalu sama.
Pemakaian:  python scripts/buat_tangkapan_layar.py
"""
import builtins
import io
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from rich.console import Console  # noqa: E402

from database import Database  # noqa: E402
from main import buat_aplikasi  # noqa: E402

KELUAR = ["0"]
SESI = {
    "01_menu_utama": ["0"],
    "02_pengguna": ["1", "2", "mahasiswa", "2304", "Dewi", "dewi@mail.com",
                    "2", "mahasiswa", "2301", "Eko", "eko@mail.com",
                    "2", "mahasiswa", "2305", "Eko", "eko-mail.com",
                    "1", "0", "0"],
    "03_course_dan_detail": ["2", "1", "5", "1", "0", "0"],
    "04_modul_dan_konten": ["3", "4", "2", "video", "Video Tambahan", "20",
                            "4", "2", "kuis", "Kuis Dua", "5", "150",
                            "5", "5", "", "25",
                            "6", "5", "y",
                            "0", "2", "5", "1", "0", "0"],
    "05_pendaftaran": ["4", "1", "1", "5", "1", "1", "3", "1", "2", "5", "2", "2", "0", "0"],
    "06_progres_berhasil": ["5", "1", "3", "1", "2", "3", "1", "", "2", "3", "2", "85",
                            "2", "3", "3", "60", "1", "3", "1", "0", "0"],
    "07_progres_gagal": ["5", "2", "3", "2", "", "2", "3", "2", "150", "2", "3", "2", "A",
                         "2", "5", "1", "", "2", "3", "999", "", "0", "0"],
    "08_ubah_dan_hapus": ["2", "3", "1", "", "1", "4", "2", "y", "5", "2", "1", "0",
                          "1", "4", "1", "y", "0", "0"],
}


def ke_png(jalur_svg):
    """Opsional: ubah SVG ke PNG jika cairosvg terpasang (pip install cairosvg)."""
    try:
        import cairosvg
    except ImportError:
        return
    svg = jalur_svg.read_text(encoding="utf-8").replace("Fira Code, monospace", "DejaVu Sans Mono, monospace")
    cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=str(jalur_svg.with_suffix(".png")), scale=1.2)


def jalankan_sesi(nama, masukan, folder_keluaran):
    with tempfile.TemporaryDirectory() as tmp:
        db = Database(Path(tmp) / "lms.db")
        db.inisialisasi(data_contoh=True)
        console = Console(record=True, width=100, force_terminal=True, file=io.StringIO(), color_system="truecolor")
        antrean = iter(masukan)

        def input_terskrip(prompt=""):
            jawaban = next(antrean)
            console.print(jawaban, markup=False, highlight=False)
            return jawaban

        asli = builtins.input
        builtins.input = input_terskrip
        try:
            buat_aplikasi(db, console).jalankan()
        finally:
            builtins.input = asli
        teks = console.export_text(clear=False)
        jalur_svg = folder_keluaran / f"{nama}.svg"
        console.save_svg(str(jalur_svg), title="Mini LMS")
        ke_png(jalur_svg)
        return teks


if __name__ == "__main__":
    keluaran = ROOT / "docs" / "tangkapan_layar"
    keluaran.mkdir(parents=True, exist_ok=True)
    semua = {}
    for nama, masukan in SESI.items():
        semua[nama] = jalankan_sesi(nama, masukan, keluaran)
        print(f"{nama}.svg dibuat")
    if "--teks" in sys.argv:
        for nama, teks in semua.items():
            print("=" * 30, nama)
            print(teks)

"""
main.py - Titik masuk proyek
Analisis Gaya pada Struktur Rangka Batang (Truss) Atap | Metode Numerik 2026/2027 | Tim 1

Letakkan file ini di folder utama repo (sejajar dengan src/ dan figures/).

Cara pakai:
    python main.py              -> menu interaktif
    python main.py spl          -> SPL: Gauss, LU, Gauss-Seidel  (P10)
    python main.py akar         -> Akar persamaan: Bagi Dua, Newton-Raphson, Secant (P10)
    python main.py regresi      -> Regresi + validasi numpy + analisis galat (P11)
    python main.py semua        -> jalankan ketiganya berurutan
"""
import os
import sys
import runpy
import argparse

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
sys.path.insert(0, SRC)   # agar import antar-modul di src/ (truss_model, spl_gauss, ...) berhasil

# nama perintah -> (deskripsi, file di src/)
MODUL = {
    "spl":     ("SPL: Eliminasi Gauss, Dekomposisi LU, Gauss-Seidel (P10)", "spl_gauss.py"),
    "akar":    ("Akar persamaan: Bagi Dua, Newton-Raphson, Secant (P10)", "akar_persamaan.py"),
    "regresi": ("Regresi, validasi numpy.linalg.solve, analisis galat (P11)",
                "p11_regresi_validasi_galat.py"),
}


def jalankan(kunci):
    deskripsi, berkas = MODUL[kunci]
    print("\n" + "#" * 78)
    print(f"# {deskripsi}")
    print(f"# src/{berkas}")
    print("#" * 78 + "\n")
    # Skrip di src/ memakai import antar-modul dan menyimpan grafik ke ../figures,
    # sehingga working directory dipindah ke src/.
    lama = os.getcwd()
    os.chdir(SRC)
    try:
        runpy.run_path(os.path.join(SRC, berkas), run_name="__main__")
    finally:
        os.chdir(lama)


def menu():
    daftar = list(MODUL)
    while True:
        print("\n=== ANALISIS GAYA TRUSS ATAP - METODE NUMERIK ===")
        for i, k in enumerate(daftar, 1):
            print(f"  {i}. {MODUL[k][0]}")
        print(f"  {len(daftar) + 1}. Jalankan semua")
        print("  0. Keluar")
        pilih = input("Pilih menu: ").strip()
        if pilih == "0":
            break
        elif pilih == str(len(daftar) + 1):
            for k in daftar:
                jalankan(k)
        elif pilih.isdigit() and 1 <= int(pilih) <= len(daftar):
            jalankan(daftar[int(pilih) - 1])
        else:
            print("Pilihan tidak valid.")


def main():
    parser = argparse.ArgumentParser(description="Analisis gaya truss atap (Metode Numerik)")
    parser.add_argument("perintah", nargs="?", choices=list(MODUL) + ["semua"],
                        help="modul yang dijalankan; kosongkan untuk menu interaktif")
    args = parser.parse_args()

    if not os.path.isdir(SRC):
        sys.exit(f"Folder src/ tidak ditemukan di {ROOT}")

    if args.perintah is None:
        menu()
    elif args.perintah == "semua":
        for k in MODUL:
            jalankan(k)
    else:
        jalankan(args.perintah)


if __name__ == "__main__":
    main()


import numpy as np

# =====================================================
# PROGRAM PENYELESAIAN SISTEM PERSAMAAN LINEAR (SPL)
# METODE GAUSS, LU, DAN GAUSS-SEIDEL
# =====================================================

np.set_printoptions(precision=6, suppress=True)

# -----------------------------------------------------
# A. DATA DAN MATRIKS
# -----------------------------------------------------

A = np.array([
    [1, 0, 0, 1, 0.8, 0],
    [0, 1, 0, 0, 0.6, 0],
    [0, 0, 0, -1, 0, -0.8],
    [0, 0, 1, 0, 0, 0.6],
    [0, 0, 0, 0, -0.8, 0.8],
    [0, 0, 0, 0, -0.6, -0.6]
], dtype=float)

b = np.array([0, 0, 0, 0, 0, 10], dtype=float)

nama_variabel = ["Ax", "Ay", "By", "FAB", "FAC", "FBC"]

print("=" * 75)
print("PENYELESAIAN SISTEM PERSAMAAN LINEAR")
print("=" * 75)

print("\nMatriks A:")
print(A)

print("\nMatriks B:")
print(b)


# -----------------------------------------------------
# B. METODE ELIMINASI GAUSS
# -----------------------------------------------------

def eliminasi_gauss(A, b):

    A = A.copy()
    b = b.copy()

    n = len(b)

    print("\nMATRIKS AWAL GAUSS")
    print(np.column_stack((A, b)))

    # Eliminasi maju dengan partial pivoting
    for i in range(n):

        pivot = i + np.argmax(np.abs(A[i:, i]))

        A[[i, pivot]] = A[[pivot, i]]
        b[[i, pivot]] = b[[pivot, i]]

        for j in range(i + 1, n):

            faktor = A[j, i] / A[i, i]

            A[j, i:] -= faktor * A[i, i:]
            b[j] -= faktor * b[i]

            print(f"\nOperasi R{j+1} = R{j+1} - "
                  f"({faktor:.6f}) R{i+1}")

    print("\nMATRIKS SEGITIGA ATAS:")
    print(np.column_stack((A, b)))

    # Substitusi mundur
    x = np.zeros(n)

    for i in range(n - 1, -1, -1):

        x[i] = (
            b[i] - np.dot(A[i, i+1:], x[i+1:])
        ) / A[i, i]

    return x


# -----------------------------------------------------
# C. METODE DEKOMPOSISI LU
# PA = LU
# -----------------------------------------------------

def dekomposisi_lu(A, b):

    A = A.copy()
    n = len(b)

    L = np.eye(n)
    U = A.copy()
    P = np.eye(n)

    for i in range(n):

        pivot = i + np.argmax(np.abs(U[i:, i]))

        U[[i, pivot]] = U[[pivot, i]]
        P[[i, pivot]] = P[[pivot, i]]

        if i > 0:
            L[[i, pivot], :i] = L[[pivot, i], :i]

        for j in range(i + 1, n):

            faktor = U[j, i] / U[i, i]

            L[j, i] = faktor
            U[j, i:] -= faktor * U[i, i:]

    print("\nMATRIKS PERMUTASI P:")
    print(P)

    print("\nMATRIKS L:")
    print(L)

    print("\nMATRIKS U:")
    print(U)

    # Substitusi maju
    y = np.linalg.solve(L, P @ b)

    print("\nHASIL SUBSTITUSI MAJU:")
    print(y)

    # Substitusi mundur
    x = np.linalg.solve(U, y)

    return x, L, U, P


# -----------------------------------------------------
# D. METODE GAUSS-SEIDEL
# Menggunakan persamaan normal A.T @ A
# -----------------------------------------------------

def gauss_seidel(A, b, tol=1e-8, max_iter=1000):

    M = A.T @ A
    c = A.T @ b

    n = len(c)

    x = np.zeros(n)
    tabel_iterasi = []

    print("\nMATRIKS NORMAL M = A.T @ A:")
    print(M)

    print("\nVEKTOR c = A.T @ b:")
    print(c)

    for k in range(1, max_iter + 1):

        x_lama = x.copy()

        for i in range(n):

            jumlah = 0

            for j in range(n):

                if j != i:
                    jumlah += M[i, j] * x[j]

            x[i] = (c[i] - jumlah) / M[i, i]

        # Galat maksimum absolut
        error = np.max(np.abs(x - x_lama))

        # Residual persamaan normal
        residual = np.max(np.abs(M @ x - c))

        tabel_iterasi.append([
            k, *x.copy(), error, residual
        ])

        if error < tol:
            return x, tabel_iterasi

    raise ValueError("Gauss-Seidel tidak konvergen")


# -----------------------------------------------------
# E. MENJALANKAN KETIGA METODE
# -----------------------------------------------------

hasil_gauss = eliminasi_gauss(A, b)

hasil_lu, L, U, P = dekomposisi_lu(A, b)

hasil_gs, tabel_iterasi = gauss_seidel(A, b)


# -----------------------------------------------------
# F. HASIL ELIMINASI GAUSS
# -----------------------------------------------------

print("\n" + "=" * 75)
print("HASIL ELIMINASI GAUSS")
print("=" * 75)

for nama, nilai in zip(nama_variabel, hasil_gauss):
    print(f"{nama:10s} = {nilai:.10f} kN")


# -----------------------------------------------------
# G. HASIL DEKOMPOSISI LU
# -----------------------------------------------------

print("\n" + "=" * 75)
print("HASIL DEKOMPOSISI LU")
print("=" * 75)

for nama, nilai in zip(nama_variabel, hasil_lu):
    print(f"{nama:10s} = {nilai:.10f} kN")


# -----------------------------------------------------
# H. HASIL GAUSS-SEIDEL
# -----------------------------------------------------

print("\n" + "=" * 75)
print("HASIL GAUSS-SEIDEL")
print("=" * 75)

for nama, nilai in zip(nama_variabel, hasil_gs):
    print(f"{nama:10s} = {nilai:.10f} kN")

print("\nJumlah iterasi:", len(tabel_iterasi))
print("Galat akhir:", f"{tabel_iterasi[-1][-2]:.12e}")


# -----------------------------------------------------
# I. TABEL ITERASI GAUSS-SEIDEL
# -----------------------------------------------------

print("\n" + "=" * 125)
print("TABEL ITERASI GAUSS-SEIDEL")
print("=" * 125)

print(
    f"{'Iterasi':>8}"
    f"{'Ax':>12}"
    f"{'Ay':>12}"
    f"{'By':>12}"
    f"{'FAB':>12}"
    f"{'FAC':>12}"
    f"{'FBC':>12}"
    f"{'Galat':>15}"
    f"{'Residual':>15}"
)

print("-" * 125)

for data in tabel_iterasi:

    print(
        f"{int(data[0]):8d}"
        + "".join(f"{v:12.6f}" for v in data[1:7])
        + f"{data[7]:15.8e}"
        + f"{data[8]:15.8e}"
    )


# -----------------------------------------------------
# J. VALIDASI HASIL
# -----------------------------------------------------

print("\n" + "=" * 75)
print("VALIDASI HASIL")
print("=" * 75)

print("\nResidual Eliminasi Gauss:")
print(A @ hasil_gauss - b)

print("\nResidual Dekomposisi LU:")
print(A @ hasil_lu - b)

print("\nResidual Gauss-Seidel:")
print(A @ hasil_gs - b)

print("\nValidasi PA = LU:")
print(np.allclose(P @ A, L @ U))


# -----------------------------------------------------
# K. PERBANDINGAN KETIGA METODE
# -----------------------------------------------------

print("\n" + "=" * 90)
print("PERBANDINGAN HASIL KETIGA METODE")
print("=" * 90)

print(
    f"{'Variabel':<12}"
    f"{'Gauss':>18}"
    f"{'LU':>18}"
    f"{'Gauss-Seidel':>20}"
)

print("-" * 90)

for i, nama in enumerate(nama_variabel):

    print(
        f"{nama:<12}"
        f"{hasil_gauss[i]:18.8f}"
        f"{hasil_lu[i]:18.8f}"
        f"{hasil_gs[i]:20.8f}"
    )


# -----------------------------------------------------
# L. KESIMPULAN
# -----------------------------------------------------

print("\n" + "=" * 75)
print("KESIMPULAN")
print("=" * 75)

print("1. Eliminasi Gauss berhasil menyelesaikan SPL.")
print("2. Dekomposisi LU berhasil menyelesaikan SPL.")
print("3. Gauss-Seidel berhasil mencapai konvergensi.")
print("4. Ketiga metode menghasilkan solusi yang konsisten.")

print("\nInterpretasi gaya:")
print("FAB = Gaya tarik")
print("FAC = Gaya tekan")
print("FBC = Gaya tekan")

print("\nPROGRAM SELESAI")

import matplotlib.pyplot as plt

# Hasil perhitungan
nama = ['Ax', 'Ay', 'By', 'FAB', 'FAC', 'FBC']
nilai = [0, 5, 5, 6.667, -8.333, -8.333]

plt.figure(figsize=(9, 5))
bars = plt.bar(nama, nilai)

plt.axhline(y=0, color='black', linewidth=0.8)
plt.title('Grafik Hasil Perhitungan Metode Numerik')
plt.xlabel('Komponen Gaya')
plt.ylabel('Gaya (kN)')
plt.grid(axis='y', linestyle='--', alpha=0.5)

# Menampilkan nilai di atas/bawah batang
for bar, v in zip(bars, nilai):
    posisi = v + 0.2 if v >= 0 else v - 0.5
    plt.text(
        bar.get_x() + bar.get_width()/2,
        posisi,
        f'{v:.3f}',
        ha='center'
    )

plt.tight_layout()
plt.show()

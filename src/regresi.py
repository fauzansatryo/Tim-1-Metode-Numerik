"""
P11 - Implementasi Regresi, Validasi dengan numpy.linalg.solve, dan Analisis Galat
Proyek: Analisis Gaya pada Struktur Rangka Batang (Truss) Atap

File MANDIRI (hanya butuh numpy & matplotlib). Satuan: m, kN. Gaya tarik (+), tekan (-).
Jalankan: python p11_regresi_validasi_galat.py
"""
import os
import numpy as np
import matplotlib
# matplotlib.use("Agg")
import matplotlib.pyplot as plt

np.set_printoptions(precision=4, suppress=True)

# =====================================================================
# 1. MODEL TRUSS (8 joint, 13 batang, 3 reaksi -> 16 persamaan)
# =====================================================================
MEMBERS = [(1, 2), (2, 3), (3, 4), (4, 5),        # B1-B4  batang bawah
           (1, 6), (6, 7), (7, 8), (8, 5),        # B5-B8  batang atas
           (2, 6), (3, 7), (4, 8),                # B9-B11 vertikal
           (6, 3), (3, 8)]                        # B12-B13 diagonal
M = len(MEMBERS)

# Beban kombinasi 1.2D + 1.6L + 1.0W per joint (Fx, Fy) dalam kN
LOADS = {1: (0, -2.5 * 1.2 - 1.5 * 1.6),
         5: (0, -2.5 * 1.2 - 1.5 * 1.6),
         6: (-1.34, -5 * 1.2 - 3 * 1.6 - 2.68),
         7: (-0.67, -5 * 1.2 - 3 * 1.6 - 1.34),
         8: (0, -5 * 1.2 - 3 * 1.6)}


def nodes(h=3.0):
    """Koordinat joint; h = tinggi puncak atap."""
    return np.array([[0, 0], [3, 0], [6, 0], [9, 0], [12, 0],
                     [3, h / 2], [6, h], [9, h / 2]], dtype=float)


def build_system(h=3.0, scale=1.0):
    """Susun A x = b, x = [F1..F13, Rx1, Ry1, Ry5]."""
    xy = nodes(h)
    A = np.zeros((16, M + 3))
    b = np.zeros(16)
    for k, (i, e) in enumerate(MEMBERS):
        d = xy[e - 1] - xy[i - 1]
        c, s = d / np.hypot(*d)
        A[2 * (i - 1), k] += c;  A[2 * (i - 1) + 1, k] += s
        A[2 * (e - 1), k] -= c;  A[2 * (e - 1) + 1, k] -= s
    A[0, M], A[1, M + 1], A[9, M + 2] = 1, 1, 1
    for n, (fx, fy) in LOADS.items():
        b[2 * (n - 1)] -= scale * fx
        b[2 * (n - 1) + 1] -= scale * fy
    return A, b


# =====================================================================
# 2. SOLVER SPL BUATAN SENDIRI
# =====================================================================
def gauss(A, b):
    """Eliminasi Gauss + partial pivoting + substitusi mundur."""
    A, b = A.astype(float).copy(), b.astype(float).copy()
    n = len(b)
    for k in range(n - 1):
        p = k + np.argmax(np.abs(A[k:, k]))
        A[[k, p]], b[[k, p]] = A[[p, k]], b[[p, k]]
        for i in range(k + 1, n):
            f = A[i, k] / A[k, k]
            A[i, k:] -= f * A[k, k:]
            b[i] -= f * b[k]
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (b[i] - A[i, i + 1:] @ x[i + 1:]) / A[i, i]
    return x


def rel_err(x, ref):
    return np.linalg.norm(x - ref) / np.linalg.norm(ref)


# =====================================================================
# 3. REGRESI POLINOMIAL (persamaan normal diselesaikan dengan Gauss)
# =====================================================================
def vander(x, deg):
    return np.vander(x, deg + 1, increasing=True)      # 1, x, x^2, ...


def poly_fit(x, y, deg, solver=gauss):
    V = vander(x, deg)
    return solver(V.T @ V, V.T @ y)


def poly_pred(a, x):
    return vander(x, len(a) - 1) @ a


def metrics(y, yhat, p):
    n = len(y)
    sse = np.sum((y - yhat) ** 2)
    r2 = 1 - sse / np.sum((y - y.mean()) ** 2)
    return dict(SSE=sse, RMSE=np.sqrt(sse / n),
                R2=r2, R2adj=1 - (1 - r2) * (n - 1) / (n - p),
                MAPE=np.mean(np.abs((y - yhat) / y)) * 100)


def loocv_rmse(V, y):
    Q, _ = np.linalg.qr(V)
    h = np.sum(Q ** 2, axis=1)
    e = y - Q @ (Q.T @ y)
    return np.sqrt(np.mean((e / (1 - h)) ** 2))


# =====================================================================
# 4. PROGRAM UTAMA
# =====================================================================
if __name__ == "__main__":
    os.makedirs("../figures", exist_ok=True)

    # ---------------------------------------------------------------
    # A. VALIDASI GAYA BATANG: Gauss buatan sendiri vs numpy.linalg.solve
    # ---------------------------------------------------------------
    print("=" * 78)
    print("A. VALIDASI GAYA BATANG TRUSS (kombinasi 1.2D + 1.6L + 1.0W)")
    print("=" * 78)
    A, b = build_system()
    x_gauss = gauss(A, b)
    x_np = np.linalg.solve(A, b)
    print(f"{'Batang':<8}{'Gauss (kN)':>12}{'numpy (kN)':>12}{'|selisih|':>13}{'galat rel %':>14}")
    for k, (i, e) in enumerate(MEMBERS):
        sel = abs(x_gauss[k] - x_np[k])
        gr = 0 if abs(x_np[k]) < 1e-9 else sel / abs(x_np[k]) * 100
        print(f"B{k+1:<2}({i}-{e}) {x_gauss[k]:>12.4f}{x_np[k]:>12.4f}{sel:>13.2e}{gr:>14.2e}")
    print(f"\nGalat relatif vektor  : {rel_err(x_gauss, x_np):.2e}")
    print(f"Residual ||Ax - b||   : Gauss = {np.linalg.norm(A @ x_gauss - b):.2e}, "
          f"numpy = {np.linalg.norm(A @ x_np - b):.2e}")
    print(f"Angka kondisi cond(A) : {np.linalg.cond(A):.3f}")
    print(f"Cek keseimbangan global: sum(Ry) = {x_np[M+1] + x_np[M+2]:.4f} kN, "
          f"sum(beban Fy) = {-sum(v[1] for v in LOADS.values()):.4f} kN")

    # ---------------------------------------------------------------
    # B. REGRESI 1: gaya batang kritis vs faktor beban (lambda) -> linier
    # ---------------------------------------------------------------
    print("\n" + "=" * 78)
    print("B. REGRESI LINIER: gaya tekan B5 vs faktor beban lambda")
    print("=" * 78)
    lam = np.linspace(0.5, 2.0, 7)
    f_lam = np.array([-gauss(*build_system(scale=l))[4] for l in lam])
    a_lin = poly_fit(lam, f_lam, 1)
    a_np1 = np.polyfit(lam, f_lam, 1)[::-1]
    m1 = metrics(f_lam, poly_pred(a_lin, lam), 2)
    print(f"Model  : F = {a_lin[0]:.3e} + {a_lin[1]:.4f} * lambda   (R2 = {m1['R2']:.6f})")
    print(f"Selisih koefisien vs np.polyfit: {np.max(np.abs(a_lin - a_np1)):.2e}")

    E, T, K, SF, d_pipa = 200e6, 0.004, 1.0, 1.67, 0.080     # Euler, pipa D80 t4
    xy = nodes()
    L5 = np.hypot(*(xy[5] - xy[0]))
    I = np.pi / 64 * (d_pipa**4 - (d_pipa - 2 * T)**4)
    cap = np.pi**2 * E * I / (K * L5)**2 / SF
    lam_max = (cap - a_lin[0]) / a_lin[1]
    print(f"Kapasitas tekan B5 (pipa D80x4, Euler/SF) = {cap:.3f} kN")
    print(f"Faktor beban maksimum aman lambda_maks   = {lam_max:.3f}")

    # ---------------------------------------------------------------
    # C. REGRESI 2: gaya B5 vs tinggi puncak -> polinomial berderajat 1..6
    # ---------------------------------------------------------------
    print("\n" + "=" * 78)
    print("C. REGRESI POLINOMIAL: gaya tekan B5 vs tinggi puncak h")
    print("=" * 78)
    h_tr = np.linspace(1.5, 4.5, 11)
    y_tr = np.array([-gauss(*build_system(h=h))[4] for h in h_tr])
    h_te = np.linspace(1.5, 4.5, 41)
    y_te = np.array([-gauss(*build_system(h=h))[4] for h in h_te])

    print(f"{'Der':<5}{'R2':>10}{'R2adj':>10}{'RMSE':>10}{'MAPE%':>9}"
          f"{'RMSE uji':>11}{'LOOCV':>10}")
    res = {}
    for d in range(1, 7):
        V = vander(h_tr, d)
        ref = np.linalg.lstsq(V, y_tr, rcond=None)[0]      # referensi stabil
        a = poly_fit(h_tr, y_tr, d)
        mt = metrics(y_tr, poly_pred(a, h_tr), d + 1)
        rm_te = np.sqrt(np.mean((y_te - poly_pred(a, h_te)) ** 2))
        cv = loocv_rmse(V, y_tr)
        res[d] = dict(a=a, ref=ref, cV=np.linalg.cond(V), cN=np.linalg.cond(V.T @ V),
                      rm_te=rm_te, cv=cv)
        print(f"{d:<5}{mt['R2']:>10.6f}{mt['R2adj']:>10.6f}{mt['RMSE']:>10.5f}"
              f"{mt['MAPE']:>9.3f}{rm_te:>11.5f}{cv:>10.5f}")
    print("\nCatatan: derajat 3-4 cukup baik untuk 11 titik data; derajat 6 berisiko overfit.")

    # ---------------------------------------------------------------
    # D. ANALISIS GALAT
    # ---------------------------------------------------------------
    print("\n" + "=" * 78)
    print("D. ANALISIS GALAT KOEFISIEN REGRESI")
    print("=" * 78)
    print(f"{'Der':<5}{'cond(V)':>11}{'cond(VtV)':>12}{'Gauss vs ref':>14}"
          f"{'np.solve vs ref':>17}{'Gauss vs np.solve':>19}{'polyfit vs ref':>16}")
    ea, en, eg = [], [], []
    for d in range(1, 7):
        V = vander(h_tr, d)
        a_g = res[d]["a"]
        a_n = np.linalg.solve(V.T @ V, V.T @ y_tr)
        a_p = np.polyfit(h_tr, y_tr, d)[::-1]
        ref = res[d]["ref"]
        ea.append(rel_err(a_g, ref)); en.append(rel_err(a_n, ref))
        eg.append(rel_err(a_g, a_n))
        print(f"{d:<5}{res[d]['cV']:>11.2e}{res[d]['cN']:>12.2e}{ea[-1]:>14.2e}"
              f"{en[-1]:>17.2e}{eg[-1]:>19.2e}{rel_err(a_p, ref):>16.2e}")

    print("\nPerbaikan kondisi dengan standardisasi z = (h - mean)/std:")
    print(f"{'Der':<5}{'cond(VtV) asli':>16}{'cond(VtV) z':>14}{'galat Gauss asli':>19}{'galat Gauss z':>16}")
    z = (h_tr - h_tr.mean()) / h_tr.std()
    ez = []
    for d in range(1, 7):
        Vz = vander(z, d)
        ref_z = np.linalg.lstsq(Vz, y_tr, rcond=None)[0]
        ez.append(rel_err(gauss(Vz.T @ Vz, Vz.T @ y_tr), ref_z))
        print(f"{d:<5}{res[d]['cN']:>16.2e}{np.linalg.cond(Vz.T @ Vz):>14.2e}"
              f"{ea[d-1]:>19.2e}{ez[-1]:>16.2e}")

    # ---------------------------------------------------------------
    # E. GRAFIK
    # ---------------------------------------------------------------
    ds = np.arange(1, 7)
    fig, ax = plt.subplots(2, 2, figsize=(12, 8.5))

    ax[0, 0].plot(lam, f_lam, "o", label="Data (SPL)")
    ax[0, 0].plot(lam, poly_pred(a_lin, lam), "-", label=f"Regresi linier (R²={m1['R2']:.4f})")
    ax[0, 0].axhline(cap, color="r", ls="--", label="Kapasitas B5")
    ax[0, 0].set(xlabel="Faktor beban λ", ylabel="Gaya tekan B5 (kN)", title="Regresi linier: gaya vs beban")
    ax[0, 0].legend()

    hh = np.linspace(1.5, 4.5, 300)
    ax[0, 1].plot(h_tr, y_tr, "ko", label="Data latih")
    for d in (1, 2, 3, 4):
        ax[0, 1].plot(hh, poly_pred(res[d]["a"], hh), label=f"Derajat {d}")
    ax[0, 1].set(xlabel="Tinggi puncak h (m)", ylabel="Gaya tekan B5 (kN)", title="Regresi polinomial")
    ax[0, 1].legend()

    ax[1, 0].semilogy(ds, [res[d]["cN"] for d in ds], "s-", label="cond(VᵀV)")
    ax[1, 0].semilogy(ds, [res[d]["cV"] for d in ds], "o-", label="cond(V)")
    ax[1, 0].semilogy(ds, ea, "^-", label="Galat Gauss vs ref")
    ax[1, 0].semilogy(ds, np.maximum(ez, 1e-17), "v-", label="Galat Gauss (z-score)")
    ax[1, 0].set(xlabel="Derajat", title="Kondisi matriks & galat koefisien")
    ax[1, 0].legend(fontsize=8); ax[1, 0].grid(True, which="both", alpha=.3)

    ax[1, 1].semilogy(ds, [res[d]["rm_te"] for d in ds], "o-", label="RMSE data uji")
    ax[1, 1].semilogy(ds, [res[d]["cv"] for d in ds], "s-", label="LOOCV RMSE")
    ax[1, 1].set(xlabel="Derajat", ylabel="RMSE (kN)", title="Pemilihan derajat polinomial")
    ax[1, 1].legend(); ax[1, 1].grid(True, which="both", alpha=.3)

    plt.tight_layout()
    plt.savefig("../figures/p11_regresi_validasi_galat.png", dpi=150)
    plt.show()       
    print("\nGrafik tersimpan: ../figures/p11_regresi_validasi_galat.png")

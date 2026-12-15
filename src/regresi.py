"""Regresi untuk truss atap.

Studi 1: Regresi linier gaya batang kritis vs faktor beban (lambda) -> beban maks aman.
Studi 2: Regresi polinomial gaya batang kritis (B5) vs tinggi puncak atap (rise).
Normal equation diselesaikan dengan Eliminasi Gauss buatan sendiri (spl_gauss.py).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from truss_model import build_system, combine, member_lengths, nodes_with_rise, MEMBERS
from spl_gauss import gauss_elimination

E, T, K, SF = 200e6, 0.004, 1.0, 1.67


def poly_regression(x, y, deg, solver=gauss_elimination):
    """Kuadrat terkecil polinomial: (V^T V) a = V^T y."""
    V = np.vander(x, deg + 1, increasing=True)
    return solver(V.T @ V, V.T @ y)


def predict(a, x):
    return np.vander(x, len(a), increasing=True) @ a


def metrics(y, yhat, p):
    n = len(y)
    sse = np.sum((y - yhat) ** 2)
    sst = np.sum((y - y.mean()) ** 2)
    r2 = 1 - sse / sst
    r2adj = 1 - (1 - r2) * (n - 1) / (n - p)
    return {"SSE": sse, "RMSE": np.sqrt(sse / n), "R2": r2, "R2adj": r2adj,
            "MaxAbsErr": np.max(np.abs(y - yhat))}


def force_vs_lambda(lams):
    """Gaya batang untuk beban (1.2D+1.6L+W) dikali lambda."""
    base = combine("Mati (D)", "Hidup (L)", "Angin (W)", factors=[1.2, 1.6, 1.0])
    out = []
    for lam in lams:
        loads = {n: (lam * fx, lam * fy) for n, (fx, fy) in base.items()}
        A, b = build_system(loads)
        out.append(gauss_elimination(A, b)[:len(MEMBERS)])
    return np.array(out)


def force_vs_rise(rises):
    loads = combine("Mati (D)", "Hidup (L)", "Angin (W)", factors=[1.2, 1.6, 1.0])
    out = []
    for h in rises:
        A, b = build_system(loads, nodes_with_rise(h))
        out.append(gauss_elimination(A, b)[:len(MEMBERS)])
    return np.array(out)


def euler_capacity(d, L):
    I = np.pi / 64 * (d**4 - (d - 2 * T)**4)
    return np.pi**2 * E * I / (K * L)**2 / SF


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)

    # ---------- Studi 1: gaya vs faktor beban ----------
    lams = np.linspace(0.5, 2.0, 7)
    F = force_vs_lambda(lams)
    B5 = -F[:, 4]          # tekan kritis (positif)
    B1 = F[:, 0]           # tarik terbesar
    a5 = poly_regression(lams, B5, 1)
    a1 = poly_regression(lams, B1, 1)
    m5 = metrics(B5, predict(a5, lams), 2)
    print("STUDI 1: regresi linier  F = a0 + a1*lambda")
    print(f"  B5 (tekan): a0={a5[0]:.4e}, a1={a5[1]:.4f} kN/lambda, R2={m5['R2']:.6f}")
    print(f"  B1 (tarik): a0={a1[0]:.4e}, a1={a1[1]:.4f} kN/lambda")

    d = 0.080              # pipa baja D=80 mm, t=4 mm (contoh)
    L5 = member_lengths()[4]
    cap = euler_capacity(d, L5)
    lam_max = (cap - a5[0]) / a5[1]
    print(f"  Kapasitas tekan B5 (d=80 mm) = {cap:.3f} kN -> lambda_maks = {lam_max:.3f}")
    print(f"  Beban kombinasi boleh dinaikkan sampai {lam_max*100:.1f}% dari beban rencana\n")

    # ---------- Studi 2: gaya vs tinggi puncak ----------
    rises = np.linspace(1.5, 4.5, 11)
    Fr = force_vs_rise(rises)
    y = -Fr[:, 4]
    print("STUDI 2: B5 (tekan) vs tinggi puncak -> perbandingan derajat polinomial")
    print(f"  {'Derajat':<9}{'R2':>10}{'R2adj':>10}{'RMSE':>12}{'MaxErr':>12}")
    fits = {}
    for deg in (1, 2, 3, 4):
        a = poly_regression(rises, y, deg)
        yhat = predict(a, rises)
        mt = metrics(y, yhat, deg + 1)
        fits[deg] = (a, yhat)
        print(f"  {deg:<9}{mt['R2']:>10.6f}{mt['R2adj']:>10.6f}{mt['RMSE']:>12.5f}{mt['MaxAbsErr']:>12.5f}")

    # ---------- Grafik ----------
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].plot(lams, B5, "o", label="Data (SPL)")
    ax[0].plot(lams, predict(a5, lams), "-", label=f"Regresi linier (R²={m5['R2']:.4f})")
    ax[0].axhline(cap, color="r", ls="--", label="Kapasitas tekan B5")
    ax[0].set(xlabel="Faktor beban λ", ylabel="Gaya tekan B5 (kN)", title="Gaya vs faktor beban")
    ax[0].legend()
    hh = np.linspace(rises.min(), rises.max(), 200)
    ax[1].plot(rises, y, "ko", label="Data (SPL)")
    for deg in (1, 2, 3):
        ax[1].plot(hh, predict(fits[deg][0], hh), label=f"Derajat {deg}")
    ax[1].set(xlabel="Tinggi puncak h (m)", ylabel="Gaya tekan B5 (kN)", title="Gaya vs tinggi puncak")
    ax[1].legend()
    plt.tight_layout()
    plt.savefig("../figures/regresi.png", dpi=150)
    print("\nGrafik tersimpan: ../figures/regresi.png")

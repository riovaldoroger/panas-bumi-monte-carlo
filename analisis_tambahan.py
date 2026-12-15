"""
ANALISIS TAMBAHAN: tabel waktu difusi dan uji sensitivitas k_krit dan gamma.

Skrip ini memakai model dan parameter dari geoterm_panas_bumi.py
(tidak ada rumus yang diubah), lalu mencetak:
  - Tabel 4 laporan: waktu mencapai E(t) = 0,5 dan 0,9 untuk beberapa spasi s
  - Tabel 6 laporan: sensitivitas P90, P50, dan rata-rata terhadap k_krit dan gamma
  - ambang apertur b saat k_eq = k_krit untuk s = 5 m dan s = 30 m

Cara menjalankan:
    python analisis_tambahan.py
"""

import numpy as np

import geoterm_panas_bumi as g

DETIK_PER_TAHUN = 365.25 * 24.0 * 3600.0


def waktu_difusi():
    """t = -ln(1 - E) L^2 / (pi^2 alpha), dengan L = s/2."""
    alpha = g.k_thermal / (g.rho_rock * g.cp_rock)
    print("\nTABEL WAKTU DIFUSI (tahun)")
    print(f"{'s (m)':>6} {'E=0,5':>10} {'E=0,9':>10}")
    for s in [5.0, 10.0, 20.0, 30.0]:
        L = s / 2.0
        t50 = -np.log(1 - 0.5) * L**2 / (np.pi**2 * alpha) / DETIK_PER_TAHUN
        t90 = -np.log(1 - 0.9) * L**2 / (np.pi**2 * alpha) / DETIK_PER_TAHUN
        print(f"{s:6g} {t50:10.4g} {t90:10.4g}")


def statistik(b, s):
    hasil = g.hitung_model(b, s)
    daya = hasil["P_electric_MW"]
    tanpa_penalti = float(np.mean(hasil["penalti"] >= 1.0) * 100.0)
    return (np.percentile(daya, 10), np.percentile(daya, 50),
            float(np.mean(daya)), tanpa_penalti)


def sensitivitas():
    """Ubah satu parameter, parameter lain tetap nominal, sampel b dan s sama."""
    rng = np.random.default_rng(g.seed)
    b = rng.uniform(g.b_min, g.b_max, g.N)
    s = rng.uniform(g.s_min, g.s_max, g.N)

    k_nominal, gamma_nominal = g.k_krit, g.gamma_short

    print("\nTABEL SENSITIVITAS (MW)")
    print(f"{'parameter':>8} {'nilai':>10} {'P90':>8} {'P50':>8} {'rata2':>8} {'% tanpa penalti':>16}")

    for k in [5e-13, 1e-12, 2e-12, 5e-12]:
        g.k_krit, g.gamma_short = k, gamma_nominal
        p90, p50, rata, tp = statistik(b, s)
        print(f"{'k_krit':>8} {k:10.1e} {p90:8.3f} {p50:8.3f} {rata:8.3f} {tp:16.1f}")

    for gam in [0.25, 0.5, 1.0, 2.0]:
        g.k_krit, g.gamma_short = k_nominal, gam
        p90, p50, rata, tp = statistik(b, s)
        print(f"{'gamma':>8} {gam:10.2f} {p90:8.3f} {p50:8.3f} {rata:8.3f} {tp:16.1f}")

    g.k_krit, g.gamma_short = k_nominal, gamma_nominal


def ambang_apertur():
    """k_eq = k_krit  =>  b = (12 k_krit s)^(1/3)."""
    print("\nAMBANG APERTUR (k_eq = k_krit)")
    for s in [5.0, 30.0]:
        b = (12.0 * g.k_krit * s) ** (1.0 / 3.0) * 1000.0
        print(f"s = {s:g} m : b = {b:.2f} mm")


if __name__ == "__main__":
    waktu_difusi()
    sensitivitas()
    ambang_apertur()

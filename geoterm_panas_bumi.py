"""
PROGRAM ESTIMASI CADANGAN PANAS BUMI
Metode volumetrik dan simulasi Monte Carlo.

CATATAN:
Parameter di bawah adalah contoh untuk pembelajaran.
Rumus difusi dan penalti hubungan pendek merupakan asumsi model,
karena rumus rinci tersebut tidak tersedia di dokumen tugas.

Cara menjalankan:
    python geoterm_panas_bumi.py              # hitung, simpan hasil, tampilkan grafik
    python geoterm_panas_bumi.py --tanpa-tampil   # tanpa jendela grafik (hanya simpan file)
"""

import argparse
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

# Folder tempat file Python ini disimpan.
FOLDER_PROGRAM = Path(__file__).resolve().parent

# Semua keluaran (grafik PNG dan Excel/CSV) disimpan di folder "hasil".
FOLDER_HASIL = FOLDER_PROGRAM / "hasil"


# ==========================================================
# TAHAP 1. INPUT PARAMETER
# ==========================================================

# Geometri reservoir (m)
panjang = 1000.0
lebar = 1000.0
tebal = 200.0

# Volume balok: V = panjang x lebar x tebal
volume = panjang * lebar * tebal

# Suhu (derajat Celsius)
T_res_C = 220.0
T_ref_C = 30.0
T_cold_C = 25.0

# Sifat batuan
rho_rock = 2700.0
cp_rock = 900.0
k_thermal = 2.5
phi_matrix = 0.05

# Sifat fluida
rho_fluid = 1000.0
cp_fluid = 4200.0

# Parameter retakan nominal
b_nom = 0.0005
s_nom = 10.0

# Umur proyek dan efisiensi pembangkit
umur_tahun = 30.0
eta_pembangkit = 0.45

# Parameter asumsi hubungan pendek termal
k_krit = 1.0e-12
gamma_short = 0.5

# Parameter Monte Carlo
N = 20000
b_min, b_max = 0.0001, 0.0010
s_min, s_max = 5.0, 30.0
seed = 42


# ==========================================================
# TAHAP 2. FUNGSI PERHITUNGAN
# ==========================================================

def hitung_model(b, s):
    """
    Menghitung properti retakan, panas tersimpan,
    faktor perolehan, dan daya listrik.
    b dan s dapat berupa angka atau array NumPy.
    """

    # 2A. Porositas retakan
    # Persamaan: phi_f = b / s
    phi_fracture = b / s

    # Porositas total: asumsi model sederhana
    phi_total = (
        phi_matrix
        + (1.0 - phi_matrix) * phi_fracture
    )
    phi_total = np.clip(phi_total, 0.0, 0.99)

    # 2B. Permeabilitas retakan menurut hukum kubik
    # Persamaan: k_eq = b^3 / (12s)
    k_eq = b**3 / (12.0 * s)

    # 2C. Panas awal yang tersimpan
    # Kapasitas panas volumetrik efektif (J/m^3 K)
    kapasitas_volumetrik = (
        (1.0 - phi_total) * rho_rock * cp_rock
        + phi_total * rho_fluid * cp_fluid
    )

    # Beda suhu dalam Celsius setara dengan beda suhu dalam K
    delta_T = T_res_C - T_ref_C

    # Persamaan: Qi = V x C_vol x delta_T
    Q_i = volume * kapasitas_volumetrik * delta_T

    # 2D. Difusi panas
    # Difusivitas termal: alpha = k / (rho x cp)
    alpha = k_thermal / (rho_rock * cp_rock)

    # Ubah umur proyek dari tahun menjadi sekon
    waktu_operasi = umur_tahun * 365.25 * 24 * 3600

    # Panjang karakteristik blok batuan
    L = np.maximum(s / 2.0, 1e-12)

    # Asumsi model difusi:
    # E(t) = 1 - exp(-pi^2 x alpha x t / L^2)
    E_t = 1.0 - np.exp(
        -(np.pi**2) * alpha * waktu_operasi / L**2
    )
    E_t = np.clip(E_t, 0.0, 1.0)

    # 2E. Penalti hubungan pendek termal
    # Jika permeabilitas melebihi nilai kritis,
    # faktor penalti menurun menurut asumsi eksponensial.
    rasio_k = k_eq / k_krit

    penalti = np.where(
        k_eq > k_krit,
        np.exp(-gamma_short * (rasio_k - 1.0)),
        1.0
    )
    penalti = np.clip(penalti, 0.0, 1.0)

    # Faktor perolehan dan energi yang dapat dipulihkan
    # Rf = E(t) x penalti
    # Qrec = Rf x Qi
    R_f = E_t * penalti
    Q_rec = R_f * Q_i

    # 2F. Daya termal rata-rata
    # P_thermal = Qrec / waktu operasi
    P_thermal_W = Q_rec / waktu_operasi

    # Efisiensi Carnot harus memakai suhu Kelvin
    T_hot_K = T_res_C + 273.15
    T_cold_K = T_cold_C + 273.15

    eta_carnot = max(
        0.0,
        1.0 - T_cold_K / T_hot_K
    )

    # Efisiensi listrik model
    eta_electric = eta_pembangkit * eta_carnot

    # Daya listrik dalam watt
    P_electric_W = P_thermal_W * eta_electric

    # Kembalikan hasil dalam bentuk dictionary
    return {
        "phi_fracture": phi_fracture,
        "phi_total": phi_total,
        "k_eq": k_eq,
        "Q_i": Q_i,
        "E_t": E_t,
        "penalti": penalti,
        "R_f": R_f,
        "Q_rec": Q_rec,
        "P_thermal_MW": P_thermal_W / 1e6,
        "eta_carnot": eta_carnot,
        "eta_electric": eta_electric,
        "P_electric_MW": P_electric_W / 1e6,
    }


# ==========================================================
# TAHAP 3. MENAMPILKAN HASIL NOMINAL
# ==========================================================

def tampilkan_hasil(judul, hasil):
    """Menampilkan hasil perhitungan nominal."""

    def nilai(kunci):
        return float(np.asarray(hasil[kunci]))

    print(f"\n--- {judul} ---")
    print(f"Porositas retakan: {nilai('phi_fracture'):.6g}")
    print(f"Porositas total: {nilai('phi_total'):.6g}")
    print(f"Permeabilitas: {nilai('k_eq'):.6e} m^2")
    print(f"Panas awal Qi: {nilai('Q_i'):.6e} J")
    print(f"Fraksi difusi E(t): {nilai('E_t'):.4f}")
    print(f"Faktor perolehan Rf: {nilai('R_f'):.4f}")
    print(f"Panas pulih Qrec: {nilai('Q_rec'):.6e} J")
    print(f"Daya termal: {nilai('P_thermal_MW'):.4f} MW")
    print(f"Efisiensi Carnot: {nilai('eta_carnot'):.4f}")
    print(f"Efisiensi listrik: {nilai('eta_electric'):.4f}")
    print(f"Daya listrik: {nilai('P_electric_MW'):.4f} MW")


# ==========================================================
# TAHAP 4. SIMULASI MONTE CARLO
# ==========================================================

def jalankan_monte_carlo():
    """Mengambil sampel b dan s, lalu menghitung daya listrik tiap sampel."""

    # Generator angka acak yang dapat diulang
    rng = np.random.default_rng(seed)

    # Ambil sampel apertur dan spasi dari distribusi seragam
    b_samples = rng.uniform(b_min, b_max, N)
    s_samples = rng.uniform(s_min, s_max, N)

    # Hitung semua sampel sekaligus
    hasil_mc = hitung_model(b_samples, s_samples)
    return b_samples, s_samples, hasil_mc


def hitung_persentil(daya_mc):
    """
    P90 konservatif = persentil ke-10
    P50 = median atau persentil ke-50
    P10 optimistis = persentil ke-90
    """
    P90 = np.percentile(daya_mc, 10)
    P50 = np.percentile(daya_mc, 50)
    P10 = np.percentile(daya_mc, 90)
    return P90, P50, P10


# ==========================================================
# TAHAP 4B. SIMPAN SEMUA HASIL ITERASI KE FILE EXCEL
# ==========================================================
# Membutuhkan: pip install openpyxl   (pandas TIDAK diperlukan)
# Jika openpyxl tidak ada, hasil disimpan ke CSV sebagai cadangan.

def simpan_excel(b_samples, s_samples, hasil_mc, hasil_nominal, P90, P50, P10):
    """Menyimpan ringkasan dan seluruh iterasi ke folder hasil/."""

    daya_mc = hasil_mc["P_electric_MW"]

    # Kolom data: (judul kolom, array nilai, format angka Excel)
    kolom_iterasi = [
        ("b apertur (mm)",        b_samples * 1000.0,           "0.0000"),
        ("s spasi (m)",           s_samples,                    "0.0000"),
        ("phi retakan",           hasil_mc["phi_fracture"],     "0.000E+00"),
        ("phi total",             hasil_mc["phi_total"],        "0.000000"),
        ("k_eq (m^2)",            hasil_mc["k_eq"],             "0.000E+00"),
        ("Qi panas awal (J)",     hasil_mc["Q_i"],              "0.000E+00"),
        ("E(t) fraksi difusi",    hasil_mc["E_t"],              "0.0000"),
        ("Penalti F_sc",          hasil_mc["penalti"],          "0.0000"),
        ("Rf faktor perolehan",   hasil_mc["R_f"],              "0.0000"),
        ("Qrec panas pulih (J)",  hasil_mc["Q_rec"],            "0.000E+00"),
        ("Daya termal (MW)",      hasil_mc["P_thermal_MW"],     "0.0000"),
        ("Daya listrik (MW)",     hasil_mc["P_electric_MW"],    "0.0000"),
    ]

    file_excel = FOLDER_HASIL / "hasil_iterasi_monte_carlo.xlsx"

    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter

        wb = Workbook()

        # ---------- Sheet 1: Ringkasan ----------
        ws_r = wb.active
        ws_r.title = "Ringkasan"
        ringkasan = [
            ("HASIL NOMINAL DAN PERSENTIL", None, None),
            ("Daya listrik nominal", float(hasil_nominal["P_electric_MW"]), "MW"),
            ("P90 (konservatif, persentil ke-10)", float(P90), "MW"),
            ("P50 (median, persentil ke-50)", float(P50), "MW"),
            ("P10 (optimistis, persentil ke-90)", float(P10), "MW"),
            ("Daya minimum", float(np.min(daya_mc)), "MW"),
            ("Daya maksimum", float(np.max(daya_mc)), "MW"),
            ("Rata-rata", float(np.mean(daya_mc)), "MW"),
            ("Jumlah iterasi (N)", int(N), ""),
            ("Efisiensi Carnot", float(hasil_mc["eta_carnot"]), ""),
            ("Efisiensi listrik", float(hasil_mc["eta_electric"]), ""),
            (None, None, None),
            ("PARAMETER INPUT", None, None),
            ("Volume reservoir", float(volume), "m^3"),
            ("T reservoir", T_res_C, "C"),
            ("T referensi", T_ref_C, "C"),
            ("T dingin", T_cold_C, "C"),
            ("Massa jenis batuan", rho_rock, "kg/m^3"),
            ("Kalor jenis batuan", cp_rock, "J/(kg K)"),
            ("Konduktivitas termal", k_thermal, "W/(m K)"),
            ("Porositas matriks", phi_matrix, ""),
            ("Massa jenis fluida", rho_fluid, "kg/m^3"),
            ("Kalor jenis fluida", cp_fluid, "J/(kg K)"),
            ("Umur proyek", umur_tahun, "tahun"),
            ("Efisiensi pembangkit", eta_pembangkit, ""),
            ("k_krit", k_krit, "m^2"),
            ("gamma penalti", gamma_short, ""),
            ("Rentang b (Monte Carlo)", f"{b_min} - {b_max}", "m"),
            ("Rentang s (Monte Carlo)", f"{s_min} - {s_max}", "m"),
            ("Seed", seed, ""),
            ("b nominal", b_nom, "m"),
            ("s nominal", s_nom, "m"),
        ]
        ws_r.append(["Besaran", "Nilai", "Satuan"])
        for baris in ringkasan:
            ws_r.append(list(baris))
        for sel in ws_r[1]:
            sel.font = Font(bold=True, color="FFFFFF")
            sel.fill = PatternFill("solid", fgColor="305496")
        for baris in ws_r.iter_rows(min_row=2):
            if baris[0].value in ("HASIL NOMINAL DAN PERSENTIL", "PARAMETER INPUT"):
                baris[0].font = Font(bold=True)
        ws_r.column_dimensions["A"].width = 38
        ws_r.column_dimensions["B"].width = 20
        ws_r.column_dimensions["C"].width = 12

        # ---------- Sheet 2: semua iterasi ----------
        ws = wb.create_sheet("Semua Iterasi")
        ws.append(["No"] + [k[0] for k in kolom_iterasi])
        for sel in ws[1]:
            sel.font = Font(bold=True, color="FFFFFF")
            sel.fill = PatternFill("solid", fgColor="305496")
            sel.alignment = Alignment(horizontal="center", wrap_text=True)

        # Pastikan semua kolom berupa array 1 dimensi sepanjang N
        data_kolom = [
            np.broadcast_to(np.asarray(k[1], dtype=float), (N,))
            for k in kolom_iterasi
        ]
        for i in range(N):
            ws.append([i + 1] + [float(d[i]) for d in data_kolom])

        # Format angka dan lebar kolom
        for j, (judul, _, fmt) in enumerate(kolom_iterasi, start=2):
            huruf = get_column_letter(j)
            ws.column_dimensions[huruf].width = max(16, len(judul) + 2)
            for sel in ws[huruf][1:]:
                sel.number_format = fmt
        ws.column_dimensions["A"].width = 8
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions

        wb.save(file_excel)
        print(f"Excel tersimpan: {file_excel}")
        print(f"Isi: sheet 'Ringkasan' dan sheet 'Semua Iterasi' ({N} baris)")

    except ImportError:
        # Cadangan: simpan CSV memakai numpy saja
        file_csv = FOLDER_HASIL / "hasil_iterasi_monte_carlo.csv"
        data_csv = np.column_stack(
            [np.arange(1, N + 1)]
            + [np.broadcast_to(np.asarray(k[1], dtype=float), (N,)) for k in kolom_iterasi]
        )
        np.savetxt(
            file_csv, data_csv, delimiter=",", comments="",
            header="No," + ",".join(k[0].replace(",", " ") for k in kolom_iterasi),
        )
        print("openpyxl belum terpasang. Jalankan: python -m pip install openpyxl")
        print(f"Sementara hasil disimpan sebagai CSV: {file_csv}")


# ==========================================================
# TAHAP 5. GRAFIK 1: HISTOGRAM MONTE CARLO
# ==========================================================

def grafik_1_histogram(daya_mc, P90, P50, P10):
    """Histogram daya listrik dengan penanda persentil."""

    # Warna khusus agar tiga persentil mudah dibedakan.
    warna_p90 = "#d62728"  # merah
    warna_p50 = "#2ca02c"  # hijau
    warna_p10 = "#9467bd"  # ungu

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.8))
    fig.suptitle("Grafik 1: Distribusi Daya Listrik dari Simulasi Monte Carlo",
                 fontsize=14, fontweight="bold")

    # Panel kiri: seluruh rentang daya.
    ax1.hist(daya_mc, bins=60, color="#6baed6", edgecolor="white", linewidth=0.5)
    ax1.axvline(P90, color=warna_p90, linestyle="--", linewidth=2.2,
                label=f"P90 konservatif = {P90:.3f} MW")
    ax1.axvline(P50, color=warna_p50, linestyle="-.", linewidth=2.2,
                label=f"P50 median = {P50:.3f} MW")
    ax1.axvline(P10, color=warna_p10, linestyle=":", linewidth=3.0,
                label=f"P10 optimistis = {P10:.3f} MW")
    ax1.set_xlabel("Daya listrik (MW)")
    ax1.set_ylabel("Jumlah simulasi pada rentang daya")
    ax1.set_title("A. Semua hasil simulasi")
    ax1.grid(axis="y", alpha=0.25)
    ax1.legend(fontsize=8, loc="upper left")

    # P50 dan P10 bisa sangat berdekatan; beri catatan eksplisit.
    if abs(P10 - P50) < 0.05:
        ax1.annotate(
            f"P50 = {P50:.3f} MW\nP10 = {P10:.3f} MW\n(hampir berimpit)",
            xy=(P50, ax1.get_ylim()[1] * 0.78),
            xytext=(max(P90 + 0.5, P50 - 7.0), ax1.get_ylim()[1] * 0.66),
            arrowprops=dict(arrowstyle="->", color="#333333"),
            fontsize=9,
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#888888", alpha=0.95),
        )

    # Panel kanan: memperbesar bagian daya rendah agar bentuk ekor terlihat.
    ax2.hist(daya_mc, bins=60,
             range=(0, max(8.0, min(12.0, float(np.max(daya_mc))))),
             color="#fdae6b", edgecolor="white", linewidth=0.5)
    ax2.axvline(P90, color=warna_p90, linestyle="--", linewidth=2.2,
                label=f"P90 = {P90:.3f} MW")
    ax2.set_xlabel("Daya listrik (MW), tampilan diperbesar")
    ax2.set_ylabel("Jumlah simulasi")
    ax2.set_title("B. Perbesaran hasil daya rendah")
    ax2.grid(axis="y", alpha=0.25)
    ax2.legend(fontsize=9)
    ax2.text(
        0.04, 0.96,
        "P50 dan P10 berada dekat nilai maksimum,\nsehingga tidak terlihat pada panel perbesaran ini.",
        transform=ax2.transAxes, va="top", fontsize=9,
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#888888", alpha=0.95),
    )
    fig.text(
        0.5, 0.005,
        "Cara baca: batang = frekuensi hasil simulasi. P90/P50/P10 adalah penanda persentil, bukan tiga daya yang dijumlahkan.\n"
        "Catatan: P90 memakai persentil ke-10, P50 ke-50, dan P10 ke-90 (konvensi probabilitas terlampaui).",
        ha="center", fontsize=9,
    )
    fig.tight_layout(rect=[0, 0.08, 1, 0.92])
    fig.savefig(FOLDER_HASIL / "grafik_1_histogram_diperjelas.png",
                dpi=180, bbox_inches="tight")


# ==========================================================
# TAHAP 6. GRAFIK 2: DIFUSI PANAS DENGAN SKALA WAKTU JELAS
# ==========================================================

def grafik_2_difusi():
    """Kurva fraksi difusi E(t) untuk beberapa spasi retakan."""

    waktu_tahun = np.linspace(0.001, umur_tahun, 1000)
    waktu_detik = waktu_tahun * 365.25 * 24.0 * 3600.0
    alpha = k_thermal / (rho_rock * cp_rock)
    spasi_pilihan = [5.0, 10.0, 20.0, 30.0]
    warna_spasi = {5.0: "#1f77b4", 10.0: "#ff7f0e", 20.0: "#2ca02c", 30.0: "#d62728"}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.8))
    fig.suptitle("Grafik 2: Model Difusi Panas untuk Beberapa Spasi Retakan",
                 fontsize=14, fontweight="bold")

    for s in spasi_pilihan:
        L = s / 2.0
        E = 1.0 - np.exp(-(np.pi**2) * alpha * waktu_detik / L**2)
        E = np.clip(E, 0.0, 1.0)
        ax1.plot(waktu_tahun, E, color=warna_spasi[s], linewidth=2.2, label=f"Spasi s = {s:g} m")
        ax2.plot(waktu_tahun, E, color=warna_spasi[s], linewidth=2.2, label=f"Spasi s = {s:g} m")

    # Panel awal memperbesar periode saat kurva paling banyak berubah.
    ax1.set_xlim(0, 5)
    ax1.set_ylim(0, 1.03)
    ax1.axhline(0.5, color="#555555", linestyle="--", linewidth=1, alpha=0.8)
    ax1.axhline(0.9, color="#555555", linestyle=":", linewidth=1.2, alpha=0.8)
    ax1.text(4.9, 0.515, "E(t) = 0,5", ha="right", va="bottom", fontsize=8)
    ax1.text(4.9, 0.915, "E(t) = 0,9", ha="right", va="bottom", fontsize=8)
    ax1.set_xlabel("Waktu operasi (tahun)")
    ax1.set_ylabel("Fraksi difusi panas E(t) (0–1)")
    ax1.set_title("A. Perbesaran 0–5 tahun")
    ax1.grid(alpha=0.25)
    ax1.legend(fontsize=8, loc="lower right")

    # Panel kanan mempertahankan rentang seluruh umur proyek.
    ax2.set_xlim(0, umur_tahun)
    ax2.set_ylim(0, 1.03)
    ax2.set_xlabel("Waktu operasi (tahun)")
    ax2.set_ylabel("Fraksi difusi panas E(t) (0–1)")
    ax2.set_title(f"B. Seluruh umur proyek: 0–{umur_tahun:g} tahun")
    ax2.grid(alpha=0.25)
    ax2.legend(fontsize=8, loc="lower right")

    # Waktu model untuk mencapai E(t)=0.5 dan 0.9:
    # E = 1 - exp(-pi^2 alpha t/L^2)  =>  t = -ln(1-E)*L^2/(pi^2 alpha)
    detik_per_tahun = 365.25 * 24.0 * 3600.0
    baris_waktu = ["Waktu mencapai tingkat fraksi menurut model:"]
    for s in spasi_pilihan:
        L = s / 2.0
        t50 = (-np.log(1.0 - 0.5) * L**2 / (np.pi**2 * alpha)) / detik_per_tahun
        t90 = (-np.log(1.0 - 0.9) * L**2 / (np.pi**2 * alpha)) / detik_per_tahun
        baris_waktu.append(f"s={s:g} m: E=0,5 pada {t50:.3g} th; E=0,9 pada {t90:.3g} th")

    fig.text(
        0.5, 0.005,
        "Persamaan asumsi: E(t) = 1 − exp(−π² α t/L²), dengan L = s/2.\n"
        + "\n".join(baris_waktu),
        ha="center", fontsize=8.5,
    )
    fig.tight_layout(rect=[0, 0.15, 1, 0.92])
    fig.savefig(FOLDER_HASIL / "grafik_2_difusi_diperjelas.png",
                dpi=180, bbox_inches="tight")


# ==========================================================
# TAHAP 7. GRAFIK 3: APERTUR, SPASI, DAN DAYA LISTRIK
# ==========================================================

def grafik_3_scatter(b_samples, s_samples, daya_mc):
    """Sebaran b dan s, diwarnai menurut daya listrik."""

    fig, ax = plt.subplots(figsize=(10.5, 6.5))
    scatter = ax.scatter(
        b_samples * 1000.0,  # konversi apertur dari meter ke milimeter untuk tampilan
        s_samples,
        c=daya_mc,
        cmap="viridis",
        s=15,
        alpha=0.75,
        edgecolors="none",
    )
    ax.set_xlabel("Apertur retakan b (mm)")
    ax.set_ylabel("Spasi retakan s (m)")
    ax.set_title("Grafik 3: Hubungan Apertur dan Spasi dengan Daya Listrik",
                 fontweight="bold")
    ax.grid(alpha=0.2)
    cbar = fig.colorbar(scatter, ax=ax, pad=0.02)
    cbar.set_label("Daya listrik hasil model (MW)")

    # Tandai titik daya minimum dan maksimum pada sampel.
    idx_min = int(np.argmin(daya_mc))
    idx_max = int(np.argmax(daya_mc))
    ax.scatter(b_samples[idx_min] * 1000.0, s_samples[idx_min], marker="X", s=110,
               color="red", edgecolors="white", linewidths=0.8,
               label=f"Daya minimum = {daya_mc[idx_min]:.3f} MW")
    ax.scatter(b_samples[idx_max] * 1000.0, s_samples[idx_max], marker="*", s=170,
               color="white", edgecolors="black", linewidths=0.8,
               label=f"Daya maksimum = {daya_mc[idx_max]:.3f} MW")
    # Garis k_eq = k_krit: b = (12 k_krit s)^(1/3). Di kiri garis tidak ada penalti.
    s_garis = np.linspace(s_min, s_max, 200)
    b_garis = (12.0 * k_krit * s_garis) ** (1.0 / 3.0) * 1000.0
    ax.plot(b_garis, s_garis, color="black", linestyle="--", linewidth=1.5,
            label="k_eq = k_krit")
    ax.legend(loc="best", fontsize=9)

    fig.text(
        0.5, 0.005,
        "Cara baca: setiap titik = satu kombinasi b dan s; warna = daya yang dihitung model.\n"
        "Persamaan retakan: k_eq = b³/(12s). Apertur pada sumbu X ditampilkan dalam mm, tetapi perhitungan menggunakan meter.\n"
        "Pola warna adalah hasil asumsi model ini, bukan bukti langsung hubungan pada reservoir nyata.",
        ha="center", fontsize=9,
    )
    fig.tight_layout(rect=[0, 0.11, 1, 1])
    fig.savefig(FOLDER_HASIL / "grafik_3_apertur_spasi_diperjelas.png",
                dpi=180, bbox_inches="tight")


# ==========================================================
# TAHAP 8. GRAFIK 4: PERSENTASE ITERASI PER RENTANG DAYA
# ==========================================================
# Membagi daya listrik menjadi beberapa rentang (bin) yang sama lebar,
# lalu menghitung berapa persen iterasi yang jatuh di tiap rentang.

def grafik_4_persentase(daya_mc, penalti):
    """Persentase iterasi pada tiap rentang daya."""

    jumlah_bin = 10
    hitung, batas = np.histogram(daya_mc, bins=jumlah_bin)
    persen = hitung / N * 100.0
    tengah = (batas[:-1] + batas[1:]) / 2.0
    lebar_bin = batas[1] - batas[0]

    idx_atas = jumlah_bin - 1                 # rentang daya paling tinggi
    idx_bawah = 0                             # rentang daya paling rendah
    idx_terbanyak = int(np.argmax(persen))    # rentang yang paling sering muncul

    warna_bar = ["#9ecae1"] * jumlah_bin
    warna_bar[idx_bawah] = "#d62728"          # merah: daya paling rendah
    warna_bar[idx_atas] = "#2ca02c"           # hijau: daya paling tinggi

    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax.bar(tengah, persen, width=lebar_bin * 0.92, color=warna_bar, edgecolor="white")
    for x, p, h in zip(tengah, persen, hitung):
        ax.text(x, p + max(persen) * 0.01, f"{p:.1f}%\n({h} iterasi)",
                ha="center", va="bottom", fontsize=8)

    ax.set_xticks(batas)
    ax.set_xticklabels([f"{v:.1f}" for v in batas], fontsize=8)
    ax.set_xlabel("Daya listrik (MW), dibagi 10 rentang sama lebar")
    ax.set_ylabel("Persentase dari seluruh iterasi (%)")
    ax.set_ylim(0, max(persen) * 1.18)
    ax.set_title("Grafik 4: Persentase Iterasi pada Tiap Rentang Daya Listrik",
                 fontweight="bold")
    ax.grid(axis="y", alpha=0.25)

    # Persentase iterasi yang tidak terkena penalti (daya maksimum model).
    persen_tanpa_penalti = float(np.mean(penalti >= 1.0) * 100.0)

    ax.legend(handles=[
        Patch(color="#2ca02c",
              label=f"Rentang daya tertinggi ({batas[-2]:.1f}–{batas[-1]:.1f} MW): {persen[idx_atas]:.1f}% iterasi"),
        Patch(color="#d62728",
              label=f"Rentang daya terendah ({batas[0]:.1f}–{batas[1]:.1f} MW): {persen[idx_bawah]:.1f}% iterasi"),
        Patch(color="#9ecae1", label="Rentang lainnya"),
    ], loc="upper center", fontsize=9)

    fig.text(
        0.5, 0.005,
        f"Cara baca: tiap batang = persen dari {N} iterasi yang dayanya berada di rentang itu. Total semua batang = 100%.\n"
        f"Iterasi tanpa penalti (F_sc = 1): {persen_tanpa_penalti:.1f}%. Rentang tersering: "
        f"{batas[idx_terbanyak]:.1f}–{batas[idx_terbanyak + 1]:.1f} MW ({persen[idx_terbanyak]:.1f}%).",
        ha="center", fontsize=9,
    )
    fig.tight_layout(rect=[0, 0.07, 1, 1])
    fig.savefig(FOLDER_HASIL / "grafik_4_persentase_iterasi_per_daya.png",
                dpi=180, bbox_inches="tight")

    print("\nGRAFIK 4: PERSENTASE ITERASI PER RENTANG DAYA")
    for i in range(jumlah_bin):
        print(f"{batas[i]:6.2f} – {batas[i+1]:6.2f} MW : {persen[i]:6.2f}% ({hitung[i]} iterasi)")


# ==========================================================
# PROGRAM UTAMA
# ==========================================================

def main():
    parser = argparse.ArgumentParser(
        description="Estimasi cadangan panas bumi: volumetrik + Monte Carlo."
    )
    parser.add_argument(
        "--tanpa-tampil", action="store_true",
        help="Jangan membuka jendela grafik; hanya simpan file ke folder hasil/.",
    )
    args = parser.parse_args()

    # Pastikan folder keluaran ada.
    FOLDER_HASIL.mkdir(exist_ok=True)

    print("\nTAHAP 1: INPUT PARAMETER")
    print(f"Volume reservoir = {volume:.3e} m^3")
    print(f"Apertur b = {b_nom} m")
    print(f"Spasi retakan s = {s_nom} m")

    print("\nTAHAP 2: PERHITUNGAN NOMINAL")
    hasil_nominal = hitung_model(b_nom, s_nom)
    print(f"phi_f = b/s = {hasil_nominal['phi_fracture']:.6g}")
    print(f"k_eq = b^3/(12s) = {hasil_nominal['k_eq']:.6e} m^2")

    print("\nTAHAP 3: HASIL PANAS DAN DAYA")
    tampilkan_hasil("HASIL NOMINAL", hasil_nominal)

    print("\nTAHAP 4: SIMULASI MONTE CARLO")
    b_samples, s_samples, hasil_mc = jalankan_monte_carlo()
    daya_mc = hasil_mc["P_electric_MW"]
    P90, P50, P10 = hitung_persentil(daya_mc)
    print(f"Jumlah simulasi: {N}")
    print(f"P90 konservatif: {P90:.4f} MW")
    print(f"P50 median: {P50:.4f} MW")
    print(f"P10 optimistis: {P10:.4f} MW")

    print("\nTAHAP 4B: MENYIMPAN HASIL ITERASI KE EXCEL")
    simpan_excel(b_samples, s_samples, hasil_mc, hasil_nominal, P90, P50, P10)

    print("\nTAHAP 5-8: MEMBUAT GRAFIK")
    grafik_1_histogram(daya_mc, P90, P50, P10)
    grafik_2_difusi()
    grafik_3_scatter(b_samples, s_samples, daya_mc)
    grafik_4_persentase(daya_mc, hasil_mc["penalti"])

    print("\nGRAFIK SELESAI")
    print(f"Empat gambar PNG disimpan di: {FOLDER_HASIL}")

    if not args.tanpa_tampil:
        plt.show()


if __name__ == "__main__":
    main()

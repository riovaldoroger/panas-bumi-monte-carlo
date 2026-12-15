# Estimasi Cadangan Panas Bumi: Metode Volumetrik dan Simulasi Monte Carlo

Proyek Fisika Komputasi. Program Python untuk memperkirakan panas tersimpan dan daya listrik dari sebuah reservoir panas bumi berretakan, dengan metode volumetrik dan simulasi Monte Carlo untuk menangani ketidakpastian apertur dan spasi retakan.

## Anggota Kelompok

| No | Nama | NIM |
|----|------|-----|
| 1 | Angelica Putri Prasetya | 2404876 |
| 2 | Mohamad Ali Rasidin | 2402071 |
| 3 | Radin Alyandru Keufkahfi | 2401726 |
| 4 | Riovaldo Roger Gilalo Ilhami | 2405696 |

Kelompok 2, Kelas Fisika-5D. Program Studi Fisika, FPMIPA, Universitas Pendidikan Indonesia.

## Dosen Pengampu

1. Prof. Dr. Lilik Hasanah, M.Si.
2. Mohammad Dharul Asmawan, M.Si.

## Ringkasan Metode

1. **Panas awal tersimpan (volumetrik).** `Qi = V × C_vol × (T_res − T_ref)`, dengan `C_vol = (1 − φ_total) ρ_batuan c_batuan + φ_total ρ_fluida c_fluida`.
2. **Properti retakan.** Porositas retakan `φ_f = b / s` dan permeabilitas hukum kubik `k_eq = b³ / (12 s)`, dengan `b` apertur dan `s` spasi retakan.
3. **Faktor perolehan.** `Rf = E(t) × F_sc`.
   - `E(t) = 1 − exp(−π² α t / L²)`, `α = k / (ρ c)`, `L = s/2` (asumsi model difusi).
   - `F_sc` = penalti hubungan pendek termal: bernilai 1 jika `k_eq ≤ k_krit`, selain itu `exp(−γ (k_eq/k_krit − 1))` (asumsi model).
4. **Daya.** `Qrec = Rf × Qi`, `P_termal = Qrec / t_operasi`, `η_Carnot = 1 − T_dingin/T_res` (dalam Kelvin), `P_listrik = P_termal × η_pembangkit × η_Carnot`.
5. **Monte Carlo.** `b` dan `s` diambil dari distribusi seragam sebanyak N = 20.000 sampel (seed 42). Hasil dilaporkan sebagai P90 (persentil ke-10, konservatif), P50 (median), dan P10 (persentil ke-90, optimistis).

> Rumus difusi dan penalti hubungan pendek adalah **asumsi model**, karena rumus rinci tidak tersedia di dokumen tugas. Semua parameter adalah contoh untuk pembelajaran.

## Struktur Repositori

```
panas-bumi-monte-carlo/
├── README.md
├── requirements.txt
├── .gitignore
├── geoterm_panas_bumi.py        # program utama
├── analisis_tambahan.py         # tabel waktu difusi dan uji sensitivitas
└── hasil/
    ├── grafik_1_histogram_diperjelas.png
    ├── grafik_2_difusi_diperjelas.png
    ├── grafik_3_apertur_spasi_diperjelas.png
    ├── grafik_4_persentase_iterasi_per_daya.png
    └── hasil_iterasi_monte_carlo.xlsx
```

## Cara Menjalankan

Butuh Python 3.9 atau lebih baru.

```bash
# 1. (opsional) buat virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux / macOS

# 2. pasang dependensi
pip install -r requirements.txt

# 3. jalankan
python geoterm_panas_bumi.py
```

Opsi `--tanpa-tampil` menyimpan semua file ke folder `hasil/` tanpa membuka jendela grafik:

```bash
python geoterm_panas_bumi.py --tanpa-tampil
```

Analisis tambahan (waktu difusi, uji sensitivitas `k_krit` dan `gamma`, ambang apertur) dijalankan terpisah. Skrip ini memakai model dan parameter yang sama dari `geoterm_panas_bumi.py`:

```bash
python analisis_tambahan.py
```

Parameter (geometri, suhu, sifat batuan dan fluida, rentang Monte Carlo) diubah langsung di bagian **TAHAP 1** pada `geoterm_panas_bumi.py`.

## Contoh Hasil

Dengan parameter bawaan:

| Besaran | Nilai |
|---------|-------|
| Volume reservoir | 2,0 × 10⁸ m³ |
| Panas awal Qi (nominal) | 9,57 × 10¹⁶ J |
| Permeabilitas nominal k_eq | 1,04 × 10⁻¹² m² |
| Daya termal nominal | 99,0 MW |
| Efisiensi listrik model | 0,178 |
| Daya listrik nominal | 17,62 MW |
| P90 (konservatif) | 3,45 MW |
| P50 (median) | 17,99 MW |
| P10 (optimistis) | 17,99 MW |
| Daya minimum / maksimum | 0,009 / 17,99 MW |

Grafik (tersimpan di `hasil/`):

![Grafik 1](hasil/grafik_1_histogram_diperjelas.png)
![Grafik 2](hasil/grafik_2_difusi_diperjelas.png)
![Grafik 3](hasil/grafik_3_apertur_spasi_diperjelas.png)

Garis putus-putus pada Grafik 3 menandai `k_eq = k_krit`, yaitu `b = (12 k_krit s)^(1/3)`: sekitar 0,39 mm untuk s = 5 m sampai 0,71 mm untuk s = 30 m.
![Grafik 4](hasil/grafik_4_persentase_iterasi_per_daya.png)

## Pembahasan Singkat

- **Distribusi daya menumpuk di nilai maksimum.** Sekitar 54% sampel tidak terkena penalti hubungan pendek (`k_eq ≤ k_krit`), sehingga dayanya sama di sekitar 18 MW. Itulah sebabnya P50 dan P10 hampir berimpit. Sampel dengan `k_eq` di atas `k_krit` menyebar dari mendekati nol sampai mendekati maksimum, dan menentukan nilai P90.
- **Difusi tidak membatasi hasil.** Dengan umur proyek 30 tahun dan spasi 5–30 m, `E(t)` bernilai 1,0 untuk semua sampel. Pada model ini, faktor perolehan praktis hanya ditentukan oleh penalti.

## Uji Sensitivitas

Satu parameter diubah, yang lain tetap nominal, dengan sampel b dan s yang sama (seed 42). Dihitung oleh `analisis_tambahan.py` (daya dalam MW).

| Parameter | Nilai | P90 | P50 | Rata-rata |
|-----------|-------|-----|-----|-----------|
| k_krit | 5 × 10⁻¹³ m² | 0,400 | 12,807 | 10,757 |
| k_krit | 10⁻¹² m² (nominal) | 3,445 | 17,987 | 13,627 |
| k_krit | 2 × 10⁻¹² m² | 10,108 | 17,988 | 16,118 |
| k_krit | 5 × 10⁻¹² m² | 17,987 | 17,988 | 17,712 |
| γ | 0,25 | 7,872 | 17,987 | 15,028 |
| γ | 0,5 (nominal) | 3,445 | 17,987 | 13,627 |
| γ | 1,0 | 0,660 | 17,987 | 12,252 |
| γ | 2,0 | 0,024 | 17,987 | 11,172 |

P90 sangat peka terhadap `k_krit` dan `γ` (0,024 sampai 17,987 MW), sehingga kedua parameter perlu dikalibrasi dengan data sebelum P90 dipakai.

## Asumsi dan Keterbatasan

- Reservoir diperlakukan sebagai balok homogen dengan satu suhu.
- Model difusi `E(t)` dan penalti `F_sc` adalah asumsi sederhana, bukan hasil kalibrasi data lapangan.
- Karena `E(t) ≈ 1`, faktor perolehan model jauh lebih tinggi daripada faktor perolehan reservoir nyata, yang umumnya hanya sebagian kecil dari panas tersimpan. Hasil daya sebaiknya dibaca sebagai hasil latihan model, bukan prediksi reservoir sesungguhnya.
- `k_krit` (10⁻¹² m²) berada dekat nilai permeabilitas nominal, sehingga hasil sangat sensitif terhadap pilihan `k_krit` dan `γ`.
- Distribusi `b` dan `s` seragam dan saling bebas; belum ada korelasi antarparameter.
- Daya dihitung sebagai rata-rata sepanjang umur proyek, tanpa penurunan suhu terhadap waktu.

## Referensi

- Carslaw, H. S., & Jaeger, J. C. (1959). *Conduction of heat in solids* (2nd ed.). Oxford University Press.
- Garg, S. K., & Combs, J. (2015). A reformulation of USGS volumetric "heat in place" resource estimation method. *Geothermics, 55*, 150–158.
- Gringarten, A. C., Witherspoon, P. A., & Ohnishi, Y. (1975). Theory of heat extraction from fractured hot dry rock. *Journal of Geophysical Research, 80*(8), 1120–1124.
- Metropolis, N., & Ulam, S. (1949). The Monte Carlo method. *Journal of the American Statistical Association, 44*(247), 335–341.
- Muffler, P., & Cataldi, R. (1978). Methods for regional assessment of geothermal resources. *Geothermics, 7*(2–4), 53–89.
- Sanyal, S. K., & Sarmiento, Z. F. (2005). Booking geothermal energy reserves. *GRC Transactions, 29*, 467–474.
- Tester, J. W., dkk. (2006). *The future of geothermal energy: Impact of enhanced geothermal systems (EGS) on the United States in the 21st century*. Massachusetts Institute of Technology.
- Williams, C. F., Reed, M. J., Mariner, R. H., DeAngelo, J., & Galanis, S. P. (2008). *Assessment of moderate- and high-temperature geothermal resources of the United States* (Fact Sheet 2008-3082). U.S. Geological Survey.
- Witherspoon, P. A., Wang, J. S. Y., Iwai, K., & Gale, J. E. (1980). Validity of cubic law for fluid flow in a deformable rock fracture. *Water Resources Research, 16*(6), 1016–1024.

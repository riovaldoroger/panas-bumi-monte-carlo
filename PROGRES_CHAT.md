# Progres Pengerjaan (Catatan untuk Melanjutkan Chat)

Tempel isi file ini ke chat baru jika batas percakapan tercapai, lalu lampirkan `geoterm_panas_bumi.py` terbaru.

## Konteks

- Mata kuliah: Fisika Komputasi (proyek kelompok).
- Topik: estimasi cadangan panas bumi, metode volumetrik dan simulasi Monte Carlo (Python).
- Tujuan: kode diunggah ke GitHub atas permintaan dosen.

**Anggota kelompok**
1. Riovaldo Roger Ilhami Gilalo (2405696)
2. Angelica Putri Prasetya (2404876)
3. Mohamad Ali Rasidin (2402071)
4. Radin Alyandru Keufkahfi (2401726)

**Dosen pengampu**
1. Prof. Dr. Lilik Hasanah, M.Si.
2. Mohammad Dharul Asmawan, M.Si.

## Yang Sudah Dikerjakan

1. Kode asli `geoterm_panas_bumi.py` ditinjau. Model berjalan dan komentar sudah jelas.
2. Kode dirapikan **tanpa mengubah rumus atau parameter**:
   - semua langkah dibungkus fungsi dan `main()` dengan `if __name__ == "__main__":`
   - keluaran (4 PNG + Excel) disimpan di folder `hasil/`
   - ditambahkan opsi `--tanpa-tampil` agar `plt.show()` tidak memblokir
3. Program dijalankan dan berhasil menghasilkan semua keluaran.
4. Dibuat: `README.md`, `requirements.txt`, `.gitignore`, `PANDUAN_GITHUB.md`, dan file ini.

## Hasil Terverifikasi (parameter bawaan)

| Besaran | Nilai |
|---------|-------|
| Daya listrik nominal | 17,62 MW |
| P90 / P50 / P10 | 3,45 / 17,99 / 17,99 MW |
| Daya min / maks | 0,009 / 17,99 MW |
| E(t) pada seluruh sampel | 1,0 (difusi tidak membatasi) |
| Sampel tanpa penalti | 53,6% |

## Temuan dan Catatan Teknis

- `E(t) = 1,0` untuk semua sampel (umur 30 tahun, s = 5–30 m), sehingga faktor perolehan hanya dibentuk oleh penalti hubungan pendek. Faktor perolehan model ≈ 0,76 rata-rata, jauh di atas reservoir nyata.
- Distribusi daya menumpuk di sekitar 18 MW (sampel tanpa penalti), dengan ekor datar ke arah 0 MW. Karena itu P50 ≈ P10.
- `k_krit = 1e-12 m²` dekat dengan `k_eq` nominal (1,04e-12 m²), sehingga hasil sensitif terhadap `k_krit` dan `gamma`.
- Rumus difusi dan penalti adalah asumsi model (rumus rinci tidak ada di dokumen tugas).

## Yang Belum / Langkah Berikutnya

- [ ] Upload ke GitHub mengikuti `PANDUAN_GITHUB.md`
- [ ] Tambahkan anggota kelompok dan dosen sebagai kolaborator (jika repo Private)
- [ ] Konfirmasi ke dosen: repo Public atau Private, dan format pengumpulan
- [ ] Cocokkan referensi di README dengan modul/referensi dari dosen
- [ ] (Opsional) Tambah analisis sensitivitas `k_krit`, `gamma`, dan umur proyek
- [ ] (Opsional) Tambah faktor perolehan tetap atau model difusi yang lebih realistis, jika dosen meminta
- [ ] (Opsional) Laporan PDF di folder `docs/`

## Struktur Repositori

```
panas-bumi-monte-carlo/
├── README.md
├── requirements.txt
├── .gitignore
├── geoterm_panas_bumi.py
├── PANDUAN_GITHUB.md
├── PROGRES_CHAT.md
└── hasil/ (4 PNG + hasil_iterasi_monte_carlo.xlsx)
```

## Cara Menjalankan

```bash
pip install -r requirements.txt
python geoterm_panas_bumi.py --tanpa-tampil
```

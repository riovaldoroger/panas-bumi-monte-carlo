# Panduan Upload ke GitHub (Langkah demi Langkah)

Ada dua cara. **Cara A (Git lewat terminal)** lebih rapi dan sebaiknya dipakai. **Cara B (lewat browser)** lebih cepat kalau belum pernah memakai Git.

Sebelum mulai, putuskan satu orang sebagai pemilik repositori. Anggota lain ditambahkan sebagai kolaborator (langkah 9).

---

## Persiapan (sekali saja)

1. Buat akun di <https://github.com> (jika belum punya).
2. Pasang Git dari <https://git-scm.com/downloads>, lalu cek di terminal:
   ```bash
   git --version
   ```
3. Atur identitas (pakai nama dan email yang sama dengan akun GitHub):
   ```bash
   git config --global user.name "Nama Anda"
   git config --global user.email "email@contoh.com"
   ```

---

## Cara A: Lewat Git (terminal)

### 1. Siapkan folder proyek
Ekstrak `panas-bumi-monte-carlo.zip`, lalu buka terminal di dalam foldernya:
```bash
cd panas-bumi-monte-carlo
```

### 2. Cek program berjalan
```bash
pip install -r requirements.txt
python geoterm_panas_bumi.py --tanpa-tampil
```
Pastikan folder `hasil/` terisi 4 gambar PNG dan 1 file Excel.

### 3. Buat repositori kosong di GitHub
1. Klik tanda **+** di kanan atas GitHub, lalu **New repository**.
2. **Repository name**: misalnya `panas-bumi-monte-carlo`.
3. **Description**: `Estimasi cadangan panas bumi: metode volumetrik dan Monte Carlo (Fisika Komputasi)`.
4. Pilih **Public** atau **Private**. Jika dosen perlu mengakses repo Private, tambahkan akun dosen sebagai kolaborator (langkah 9). Tanyakan dulu mana yang diminta dosen.
5. **Jangan** centang *Add a README*, *.gitignore*, atau *license*, karena sudah ada di folder.
6. Klik **Create repository**.

### 4. Inisialisasi Git di folder
```bash
git init
git branch -M main
```

### 5. Cek file yang akan masuk
```bash
git add .
git status
```
Pastikan tidak ada `__pycache__/` atau `.venv/` dalam daftar (sudah diatur `.gitignore`).

### 6. Commit pertama
```bash
git commit -m "Commit awal: program estimasi panas bumi Monte Carlo"
```

### 7. Hubungkan ke GitHub
Ganti `USERNAME` dengan username GitHub pemilik repositori:
```bash
git remote add origin https://github.com/USERNAME/panas-bumi-monte-carlo.git
```

### 8. Push
```bash
git push -u origin main
```
Jika diminta login, GitHub tidak menerima password akun lagi. Gunakan salah satu:
- **GitHub Desktop** atau jendela login browser yang muncul otomatis, atau
- **Personal Access Token**: GitHub → Settings → Developer settings → Personal access tokens → Generate new token (centang `repo`), lalu tempel token itu sebagai password.

Refresh halaman repositori. README dan gambar seharusnya sudah tampil.

### 9. Tambahkan anggota kelompok dan dosen
Di repositori: **Settings → Collaborators → Add people**, lalu masukkan username GitHub tiap anggota (dan dosen bila repo Private).

### 10. Kirim tautan ke dosen
Salin URL repositori, misalnya `https://github.com/USERNAME/panas-bumi-monte-carlo`, lalu kirim sesuai cara yang diminta dosen.

---

## Cara B: Lewat browser (tanpa Git)

1. Buat repositori baru (langkah 3 di atas). Kali ini boleh centang *Add a README* bila mau, nanti akan ditimpa.
2. Di halaman repositori klik **Add file → Upload files**.
3. Seret semua isi folder `panas-bumi-monte-carlo` (bukan folder luarnya): `README.md`, `requirements.txt`, `.gitignore`, `geoterm_panas_bumi.py`, `PANDUAN_GITHUB.md`, `PROGRES_CHAT.md`, dan folder `hasil/`.
4. Isi pesan commit, misalnya `Commit awal`, lalu klik **Commit changes**.

Catatan: browser menolak file di atas 25 MB dan membatasi jumlah file per unggahan (file `.gitignore` yang berawalan titik kadang tidak ikut terseret; jika begitu, buat lewat **Add file → Create new file**).

---

## Update berikutnya (setelah ada perubahan)

```bash
git add .
git commit -m "Jelaskan perubahan singkat di sini"
git push
```

Jika anggota lain ikut mengubah, ambil perubahan terbaru dulu:
```bash
git pull
```

## Kerja bareng satu kelompok

- Anggota lain mengunduh repositori dengan:
  ```bash
  git clone https://github.com/USERNAME/panas-bumi-monte-carlo.git
  ```
- Selalu `git pull` sebelum mulai bekerja agar tidak bentrok.
- Beri pesan commit yang jelas. Contoh: `Tambah grafik sensitivitas k_krit`.

## Masalah umum

| Masalah | Solusi |
|---------|--------|
| `fatal: not a git repository` | Pastikan terminal berada di dalam folder proyek, lalu `git init`. |
| `remote origin already exists` | `git remote set-url origin https://github.com/USERNAME/panas-bumi-monte-carlo.git` |
| `Authentication failed` | Pakai Personal Access Token, bukan password akun. |
| `rejected ... fetch first` | Repo di GitHub sudah berisi file (misalnya README bawaan). Jalankan `git pull origin main --allow-unrelated-histories`, selesaikan konflik jika ada, lalu `git push`. |
| Gambar tidak tampil di README | Pastikan folder `hasil/` ikut ter-upload dan nama file sama persis (huruf besar/kecil berpengaruh). |

## Daftar periksa sebelum mengirim ke dosen

- [ ] README menampilkan nama kelompok, NIM, dan dosen dengan benar
- [ ] Gambar di README tampil
- [ ] `python geoterm_panas_bumi.py --tanpa-tampil` berjalan tanpa error pada komputer yang bersih
- [ ] Tidak ada `__pycache__/` atau `.venv/` di repositori
- [ ] Semua anggota (dan dosen, jika Private) sudah ditambahkan sebagai kolaborator
- [ ] Tautan repositori sudah dicoba dibuka dari jendela incognito (untuk repo Public)

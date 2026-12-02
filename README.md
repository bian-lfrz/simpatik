# SIMPATIK SLC (Sistem Informasi Manajemen Pelatihan & Tryout Komunitas)

**SIMPATIK** adalah platform manajemen pembelajaran teknis, tryout *Capture The Flag* (CTF), administrasi keuangan, serta evaluasi perkembangan anggota berbasis web yang dirancang untuk **Solid Learning Community (SLC)**.

---

## Fitur Utama Berdasarkan Peran (Role)

1. **Admin (`role_id = 1`)**
   - Manajemen akun pengguna dan pembagian hak akses (*role*).
   - Pengelolaan jadwal pelatihan dan verifikasi pendaftaran peserta.
   - Pencatatan dan laporan keuangan / uang kas komunitas.
   - Pemantauan *Leaderboard* Tryout CTF.

2. **Pemateri (`role_id = 2`)**
   - Pembuatan dan pengelolaan materi pembelajaran serta tugas latihan.
   - Pembuatan event Tryout CTF dan pengelolaan soal (*Challenge*) bergaya CTFd (dilengkapi kategori kustom, *attachment*, *hint*, dan *flag*).
   - Pemantauan *Leaderboard* serta log pengiriman *flag* peserta.

3. **Anggota (`role_id = 3`)**
   - Pendaftaran pelatihan dan akses informasi uang kas.
   - Akses materi pembelajaran dan pengumpulan tugas latihan.
   - Pengerjaan Tryout CTF dengan filter kategori, bantuan *hint*, indikator *solved*, dan *Leaderboard* real-time.
   - Pengiriman laporan teknis (*Write-Up*) dan pemantauan nilai serta **Dashboard Hasil Evaluasi & Rapor Kesiapan Lomba**.

4. **Pembimbing (`role_id = 4`)**
   - Pemantauan jadwal, peserta pelatihan, hasil latihan, dan hasil Tryout CTF.
   - Pemeriksaan, penilaian, dan pemberian komentar pada dokumen *Write-Up* anggota.
   - Evaluasi perkembangan anggota secara menyeluruh (rekap nilai latihan, total poin CTF, rata-rata skor *Write-Up*, serta penetapan status kesiapan kompetisi dan catatan rekomendasi).

---

## Teknologi yang Digunakan

- **Backend:** Python 3, Flask (Blueprint Architecture)
- **Database:** PostgreSQL (`psycopg2`)
- **Frontend:** HTML5, CSS3 (Custom Responsive Sidebar & CTFd-style UI), Vanilla JavaScript, Jinja2 Template Engine

---

## Struktur Direktori

```text
simpatik/
├── app.py                  # Entry point aplikasi Flask & registrasi Blueprint
├── database.py             # Konfigurasi koneksi PostgreSQL
├── requirements.txt        # Daftar library Python yang dibutuhkan
├── README.md               # Dokumentasi proyek
├── routes/                 # Modul routing berdasarkan fitur
│   ├── auth.py             # Autentikasi (Login & Logout)
│   ├── akun.py             # Profil & pengaturan akun pengguna
│   ├── admin.py            # Manajemen pengguna oleh Admin
│   ├── pelatihan.py        # Jadwal & pendaftaran pelatihan
│   ├── kas.py              # Manajemen keuangan & uang kas
│   ├── materi.py           # Materi pembelajaran & tugas latihan
│   ├── tryout.py           # Event Tryout CTF, soal, submit flag, & leaderboard
│   └── writeup.py          # Pengumpulan/penilaian Write-Up & evaluasi anggota
├── static/
│   ├── css/main.css        # Stylesheet utama aplikasi
│   └── js/main.js          # Script interaktivitas UI (sidebar toggle, dll.)
└── templates/              # Template HTML Jinja2
    ├── base.html           # Layout utama (sidebar, alert, watermark)
    ├── dashboard.html      # Halaman beranda utama
    ├── auth/
    ├── akun/
    ├── admin/
    ├── pelatihan/
    ├── kas/
    ├── materi/
    ├── tryout/
    └── writeup/
```

---

## Panduan Instalasi & Menjalankan Aplikasi

### 1. Prasyarat
- Python 3.9 atau versi lebih baru
- PostgreSQL Server

### 2. Instalasi Dependensi
Clone atau masuk ke direktori proyek, buat *virtual environment* (opsional namun disarankan), lalu pasang seluruh paket dari `requirements.txt`:

```bash
python -m venv venv
# Aktivasi di Windows:
venv\Scripts\activate
# Aktivasi di Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Konfigurasi Database
1. Buat database baru di PostgreSQL (misalnya `cli_sb`).
2. Pastikan kredensial koneksi di file `database.py` (host, database, user, password, port) sudah sesuai dengan konfigurasi PostgreSQL lokalmu.
3. Jalankan skrip SQL struktur tabel utama serta kolom pendukung fitur CTF dan Evaluasi:

```sql
ALTER TABLE CHALLENGE_EVENT
ADD COLUMN IF NOT EXISTS hint TEXT;

ALTER TABLE PENGGUNA
ADD COLUMN IF NOT EXISTS status_kesiapan VARCHAR(50) DEFAULT 'Belum Dievaluasi',
ADD COLUMN IF NOT EXISTS catatan_evaluasi TEXT;
```

### 4. Jalankan Server Aplikasi
```bash
python app.py
```
Buka browser dan akses aplikasi melalui alamat:
`http://127.0.0.1:9090`

---

&copy; 2026 **SIMPATIK SLC** &bull; Developed by Bian Alfarizi

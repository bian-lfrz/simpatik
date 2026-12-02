-- ============================================================================
-- DATABASE SIMPATIK (DDL 13 TABEL + ENUM + CONSTRAINT + DML DATA DUMMY)
-- ============================================================================

-- 1. PEMBUATAN TIPE ENUM
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'enum_status_pendaftaran') THEN
        CREATE TYPE enum_status_pendaftaran AS ENUM ('Menunggu', 'Diterima', 'Ditolak', 'Dibatalkan');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'enum_kategori_challenge') THEN
        CREATE TYPE enum_kategori_challenge AS ENUM (
            'Networking',
            'Linux',
            'System Administration',
            'Web Exploitation',
            'Cryptography',
            'Forensics',
            'Reverse Engineering',
            'Binary Exploitation',
            'OSINT'
        );
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'enum_status_kesiapan') THEN
        CREATE TYPE enum_status_kesiapan AS ENUM ('Belum Siap', 'Perlu Pendalaman', 'Siap Lomba');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'enum_jenis_transaksi') THEN
        CREATE TYPE enum_jenis_transaksi AS ENUM ('Pemasukan', 'Pengeluaran');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'enum_status_transaksi') THEN
        CREATE TYPE enum_status_transaksi AS ENUM ('Lunas', 'Belum Lunas', 'Dibatalkan');
    END IF;
END
$$;

-- 2. DDL TABEL ROLES
CREATE TABLE IF NOT EXISTS roles (
    role_id     SERIAL PRIMARY KEY,
    nama_role   VARCHAR(50) NOT NULL UNIQUE
);

-- 3. DDL TABEL PENGGUNA
CREATE TABLE IF NOT EXISTS pengguna (
    pengguna_id     SERIAL PRIMARY KEY,
    username        VARCHAR(50) NOT NULL UNIQUE,
    passwords       VARCHAR(255) NOT NULL,
    nama_lengkap    VARCHAR(100) NOT NULL,
    email           VARCHAR(100) NOT NULL UNIQUE,
    role_id         INTEGER NOT NULL REFERENCES roles(role_id) ON DELETE RESTRICT,
    is_delete       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMP NOT NULL DEFAULT NOW()
);

-- 4. DDL TABEL PELATIHAN
CREATE TABLE IF NOT EXISTS pelatihan (
    pelatihan_id    SERIAL PRIMARY KEY,
    nama_pelatihan  VARCHAR(150) NOT NULL,
    tanggal_waktu   TIMESTAMP NOT NULL,
    lokasi          VARCHAR(150) NOT NULL,
    deskripsi       TEXT
);

-- 5. DDL TABEL PENDAFTARAN
CREATE TABLE IF NOT EXISTS pendaftaran (
    pendaftaran_id      SERIAL PRIMARY KEY,
    tanggal_daftar      TIMESTAMP NOT NULL DEFAULT NOW(),
    status_pendaftaran  enum_status_pendaftaran NOT NULL DEFAULT 'Menunggu',
    pengguna_id         INTEGER NOT NULL REFERENCES pengguna(pengguna_id) ON DELETE CASCADE,
    pelatihan_id        INTEGER NOT NULL REFERENCES pelatihan(pelatihan_id) ON DELETE CASCADE
);

-- 6. DDL TABEL MODUL
CREATE TABLE IF NOT EXISTS modul (
    modul_id        SERIAL PRIMARY KEY,
    judul           VARCHAR(150) NOT NULL,
    link_file       TEXT NOT NULL,
    deadline        TIMESTAMP NOT NULL,
    deskripsi       TEXT,
    pelatihan_id    INTEGER NOT NULL REFERENCES pelatihan(pelatihan_id) ON DELETE CASCADE
);

-- 7. DDL TABEL PENGUMPULAN
CREATE TABLE IF NOT EXISTS pengumpulan (
    pengumpulan_id  SERIAL PRIMARY KEY,
    link_jawaban    TEXT NOT NULL,
    catatan_anggota TEXT,
    tanggal_submit  TIMESTAMP NOT NULL DEFAULT NOW(),
    nilai           NUMERIC(5,2) NOT NULL DEFAULT 0.00 CHECK (nilai >= 0 AND nilai <= 100),
    catatan_penilai TEXT,
    modul_id        INTEGER NOT NULL REFERENCES modul(modul_id) ON DELETE CASCADE,
    username        VARCHAR(50) NOT NULL
);

-- 8. DDL TABEL TRYOUT_EVENT
CREATE TABLE IF NOT EXISTS tryout_event (
    tryout_id       SERIAL PRIMARY KEY,
    judul_tryout    VARCHAR(150) NOT NULL,
    waktu_mulai     TIMESTAMP NOT NULL,
    waktu_selesai   TIMESTAMP NOT NULL,
    deskripsi       TEXT,
    pelatih_id      INTEGER NOT NULL REFERENCES pelatihan(pelatihan_id) ON DELETE CASCADE,
    CONSTRAINT chk_waktu_tryout CHECK (waktu_selesai > waktu_mulai)
);

-- 9. DDL TABEL CHALLENGE_EVENT
CREATE TABLE IF NOT EXISTS challenge_event (
    challenge_id    SERIAL PRIMARY KEY,
    judul           VARCHAR(150) NOT NULL,
    kategori        enum_kategori_challenge NOT NULL,
    deskripsi       TEXT NOT NULL,
    flags           VARCHAR(150) NOT NULL,
    poin            INTEGER NOT NULL CHECK (poin > 0),
    link_attachment TEXT DEFAULT '-',
    hint            TEXT,
    tryout_id       INTEGER NOT NULL REFERENCES tryout_event(tryout_id) ON DELETE CASCADE
);

-- 10. DDL TABEL SUBMISSION_CTF
CREATE TABLE IF NOT EXISTS submission_ctf (
    submission_id   SERIAL PRIMARY KEY,
    submitted_flag  VARCHAR(255) NOT NULL,
    is_correct      BOOLEAN NOT NULL DEFAULT FALSE,
    waktu_submit    TIMESTAMP NOT NULL DEFAULT NOW(),
    challenge_id    INTEGER NOT NULL REFERENCES challenge_event(challenge_id) ON DELETE CASCADE,
    username        VARCHAR(50) NOT NULL
);

-- 11. DDL TABEL WRITE_UP
CREATE TABLE IF NOT EXISTS write_up (
    writeup_id          SERIAL PRIMARY KEY,
    judul               VARCHAR(150) NOT NULL,
    link_dokumentasi    TEXT NOT NULL,
    tanggal_submit      TIMESTAMP NOT NULL DEFAULT NOW(),
    pelatihan_id        INTEGER NOT NULL REFERENCES pelatihan(pelatihan_id) ON DELETE CASCADE,
    username            VARCHAR(50) NOT NULL
);

-- 12. DDL TABEL PENILAIAN_WRITEUP
CREATE TABLE IF NOT EXISTS penilaian_writeup (
    penilaian_id        SERIAL PRIMARY KEY,
    nilai_writeup       NUMERIC(5,2) NOT NULL CHECK (nilai_writeup >= 0 AND nilai_writeup <= 100),
    catatan_evaluasi    TEXT NOT NULL,
    tanggal_nilai       TIMESTAMP NOT NULL DEFAULT NOW(),
    writeup_id          INTEGER NOT NULL UNIQUE REFERENCES write_up(writeup_id) ON DELETE CASCADE
);

-- 13. DDL TABEL EVALUASI_KESIAPAN
CREATE TABLE IF NOT EXISTS evaluasi_kesiapan (
    evaluasi_id         SERIAL PRIMARY KEY,
    status_kesiapan     enum_status_kesiapan NOT NULL DEFAULT 'Belum Siap',
    catatan_rekomendasi TEXT,
    tanggal_evaluasi    TIMESTAMP NOT NULL DEFAULT NOW(),
    pengguna_id         INTEGER NOT NULL REFERENCES pengguna(pengguna_id) ON DELETE CASCADE
);

-- 14. DDL TABEL UANG_KAS
CREATE TABLE IF NOT EXISTS uang_kas (
    kas_id              SERIAL PRIMARY KEY,
    nominal             NUMERIC(12,2) NOT NULL CHECK (nominal > 0),
    periode             DATE NOT NULL,
    tanggal_bayar       TIMESTAMP NOT NULL DEFAULT NOW(),
    status_transaksi    enum_status_transaksi NOT NULL DEFAULT 'Belum Lunas',
    pengguna_id         INTEGER REFERENCES pengguna(pengguna_id) ON DELETE SET NULL,
    jenis_transaksi     enum_jenis_transaksi NOT NULL,
    keterangan          TEXT
);

-- ============================================================================
-- BERSIHKAN DATA LAMA & RESET SEQUENCE ID KE 1
-- ============================================================================
TRUNCATE TABLE
    penilaian_writeup,
    write_up,
    submission_ctf,
    challenge_event,
    tryout_event,
    pengumpulan,
    modul,
    pendaftaran,
    pelatihan,
    evaluasi_kesiapan,
    uang_kas,
    pengguna,
    roles
RESTART IDENTITY CASCADE;

ALTER TABLE pengumpulan
    ADD COLUMN IF NOT EXISTS username VARCHAR(50) NOT NULL;

ALTER TABLE submission_ctf
    ADD COLUMN IF NOT EXISTS username VARCHAR(50) NOT NULL;

ALTER TABLE write_up
    ADD COLUMN IF NOT EXISTS username VARCHAR(50) NOT NULL;

-- ============================================================================
-- DML DATA DUMMY (13 TABEL)
-- ============================================================================

-- 1. ROLES
INSERT INTO roles (role_id, nama_role) VALUES
    (1, 'Admin'),
    (2, 'Pemateri'),
    (3, 'Anggota'),
    (4, 'Pembimbing');

SELECT setval(pg_get_serial_sequence('roles', 'role_id'), 4, true);

-- 2. PENGGUNA
INSERT INTO pengguna (username, passwords, nama_lengkap, email, role_id) VALUES
    ('admin',  'P@ssw0rd', 'Admin SIMPATIK', 'admin@simpatik.id',  1),
    ('bian',   'P@ssw0rd', 'Bian',           'bian@simpatik.id',   3),
    ('sutan',  'P@ssw0rd', 'Sutan',          'sutan@simpatik.id',  3),
    ('ghulam', 'P@ssw0rd', 'Ghulam',         'ghulam@simpatik.id', 2),
    ('dimas',  'P@ssw0rd', 'Dimas',          'dimas@simpatik.id',  4);

-- 3. PELATIHAN
INSERT INTO pelatihan (nama_pelatihan, tanggal_waktu, lokasi, deskripsi) VALUES
    ('Linux System Administration & Hardening', '2026-11-25 08:00:00', 'Lab TKJ 1 SMKN 2 Jember', 'Konfigurasi Debian Server, DNS Bind9, Web Server Nginx, dan Hardening SSH.'),
    ('Enterprise Network Routing & Switching',  '2026-11-28 08:30:00', 'Lab Cisco Networking',    'Implementasi VLAN, Inter-VLAN Routing, OSPF, dan Firewall MikroTik.'),
    ('Web Exploitation & System Hardening',     '2026-12-05 09:00:00', 'Lab Komputer 2',          'Analisis kerentanan aplikasi web serta pengerasan layanan Linux.');

-- 4. PENDAFTARAN
INSERT INTO pendaftaran (status_pendaftaran, pengguna_id, pelatihan_id) VALUES
    ('Diterima', 2, 1),
    ('Diterima', 3, 1),
    ('Diterima', 2, 2),
    ('Menunggu', 3, 2),
    ('Menunggu', 2, 3);

-- 5. MODUL
INSERT INTO modul (judul, link_file, deadline, deskripsi, pelatihan_id) VALUES
    ('Modul 01 - Konfigurasi DNS Bind9 & Nginx',    'https://drive.google.com/file/d/modul-dns-nginx', '2026-11-27 23:59:00', 'Bangun zona forward/reverse DNS lokal dan virtual host HTTPS pada Nginx.', 1),
    ('Modul 02 - Hardening SSH & Firewall UFW',     'https://drive.google.com/file/d/modul-ssh-ufw',   '2026-12-04 23:59:00', 'Nonaktifkan root login, atur autentikasi key-pair, dan batasi port UFW.', 1),
    ('Modul 03 - VLAN, Trunking & OSPF Multi-Area', 'https://drive.google.com/file/d/modul-vlan-ospf', '2026-12-06 23:59:00', 'Konfigurasi trunk antar switch Cisco dan routing dinamis OSPF.', 2);

-- 6. PENGUMPULAN
INSERT INTO pengumpulan (link_jawaban, catatan_anggota, nilai, catatan_penilai, modul_id, username) VALUES
    ('https://drive.google.com/file/d/jawaban-bian-m1',  'Konfigurasi Bind9 dan Nginx selesai diuji via dig & curl.', 92.00, 'Struktur zona DNS rapi dan virtual host berjalan normal.', 1, 'bian'),
    ('https://drive.google.com/file/d/jawaban-sutan-m1', 'Sudah selesai sampai konfigurasi reverse zone DNS.',        86.50, 'Perbaiki permission direktori web root agar lebih aman.', 1, 'sutan'),
    ('https://drive.google.com/file/d/jawaban-bian-m2',  'SSH key-pair dan aturan UFW sudah diterapkan.',               0.00,  NULL, 2, 'bian');

-- 7. TRYOUT_EVENT
INSERT INTO tryout_event (judul_tryout, waktu_mulai, waktu_selesai, deskripsi, pelatih_id) VALUES
    ('Tryout Internal ITNSA & Linux #1',  '2026-11-26 08:00:00', '2026-11-26 12:00:00', 'Simulasi troubleshooting server Linux, DNS, dan hak akses sistem.', 1),
    ('Tryout Simulasi LKS Networking #2', '2026-11-29 09:00:00', '2026-11-29 13:00:00', 'Tantangan konfigurasi routing OSPF, ACL, dan analisis paket jaringan.', 2);

-- 8. CHALLENGE_EVENT
INSERT INTO challenge_event (judul, kategori, deskripsi, flags, poin, link_attachment, hint, tryout_id) VALUES
    ('Broken DNS Zone',    'System Administration', 'Server DNS mengalami kesalahan konfigurasi record TXT. Temukan flag pada domain internal simpatik.local.', 'SIMPATIK{dns_z0n3_r3c0rd_f0und}', 150, 'https://drive.google.com/file/d/chall-dns',  'Gunakan perintah dig AXFR atau cek file db.simpatik.local.', 1),
    ('Hidden SUID Binary', 'Linux',                 'Cari binary dengan bit SUID tidak wajar pada direktori sistem untuk membaca /root/flag.txt.',             'SIMPATIK{su1d_pr1v_3sc_m4st3r}', 200, 'https://drive.google.com/file/d/chall-suid', 'Jalankan find / -perm -4000 2>/dev/null.', 1),
    ('OSPF Area Mismatch', 'Networking',            'Router R1 dan R2 gagal membentuk adjacency OSPF. Perbaiki area ID dan ambil flag dari loopback R2.',         'SIMPATIK{0spf_ar3a_0_c0nn3ct3d}', 250, 'https://drive.google.com/file/d/chall-ospf', 'Periksa output show ip ospf interface.', 2);

-- 9. SUBMISSION_CTF
INSERT INTO submission_ctf (submitted_flag, is_correct, challenge_id, username) VALUES
    ('SIMPATIK{dns_z0n3_r3c0rd_f0und}', TRUE,  1, 'bian'),
    ('SIMPATIK{coba_flag_salah_dulu}',  FALSE, 2, 'bian'),
    ('SIMPATIK{su1d_pr1v_3sc_m4st3r}',  TRUE,  2, 'bian'),
    ('SIMPATIK{dns_z0n3_r3c0rd_f0und}', TRUE,  1, 'sutan'),
    ('SIMPATIK{0spf_ar3a_0_c0nn3ct3d}', TRUE,  3, 'bian');

-- 10. WRITE_UP
INSERT INTO write_up (judul, link_dokumentasi, pelatihan_id, username) VALUES
    ('Write-Up Hardening SSH & Konfigurasi DNS Bind9', 'https://docs.google.com/document/d/wu-bian-linux',   1, 'bian'),
    ('Write-Up Troubleshooting DNS & Firewall UFW',  'https://docs.google.com/document/d/wu-sutan-linux',  1, 'sutan'),
    ('Write-Up Konfigurasi VLAN & Inter-VLAN Routing', 'https://docs.google.com/document/d/wu-bian-network', 2, 'bian');

-- 11. PENILAIAN_WRITEUP
INSERT INTO penilaian_writeup (nilai_writeup, catatan_evaluasi, writeup_id) VALUES
    (92.00, 'Dokumentasi langkah demi langkah sangat jelas dan disertai bukti pengujian perintah.', 1);

-- 12. EVALUASI_KESIAPAN
INSERT INTO evaluasi_kesiapan (status_kesiapan, catatan_rekomendasi, pengguna_id) VALUES
    ('Siap Lomba',       'Penguasaan administrasi Linux dan kecepatan pemecahan soal CTF sudah sangat baik.', 2),
    ('Perlu Pendalaman', 'Perbanyak latihan konfigurasi routing dinamis OSPF dan analisis log firewall.',    3);

-- 13. UANG_KAS
INSERT INTO uang_kas (nominal, periode, status_transaksi, pengguna_id, jenis_transaksi, keterangan) VALUES
    (25000.00, '2026-11-01', 'Lunas',       2,    'Pemasukan',   'Iuran kas bulanan anggota - Bian (November 2026)'),
    (25000.00, '2026-11-01', 'Lunas',       3,    'Pemasukan',   'Iuran kas bulanan anggota - Sutan (November 2026)'),
    (25000.00, '2026-12-01', 'Belum Lunas', 2,    'Pemasukan',   'Tagihan kas bulanan anggota - Bian (Desember 2026)'),
    (15000.00, '2026-11-01', 'Lunas',       NULL, 'Pengeluaran', 'Pembelian kabel patch cord UTP dan konektor RJ45 lab');
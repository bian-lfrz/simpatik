from flask import Flask, redirect, url_for, session, render_template
from database import connectDB
from routes.auth import auth_bp
from routes.akun import akun_bp
from routes.admin import admin_bp
from routes.pelatihan import pelatihan_bp
from routes.kas import kas_bp
from routes.materi import materi_bp
from routes.tryout import tryout_bp
from routes.writeup import writeup_bp

app = Flask(__name__)
app.secret_key = "P@ssw0rdKelompok02."

app.register_blueprint(auth_bp)
app.register_blueprint(akun_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(pelatihan_bp)
app.register_blueprint(kas_bp)
app.register_blueprint(materi_bp)
app.register_blueprint(tryout_bp)
app.register_blueprint(writeup_bp)

@app.route("/")
def index():
    if "pengguna_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("auth.login"))

@app.route("/dashboard")
def dashboard():
    if "pengguna_id" not in session:
        return redirect(url_for("auth.login"))

    role_id = session.get("role_id")
    pengguna_id = session.get("pengguna_id")

    data = {
        "persen_utama": 0,
        "label_ring": "progres",
        "hero_judul": "Aktivitas komunitas berjalan optimal minggu ini",
        "hero_sub": "Pantau perkembangan pelatihan, tryout CTF, dan kesiapan kompetisi secara real-time.",
        "hero_stats": [],
        "agenda": [],
        "kpi": []
    }

    conn, cur = connectDB()
    if conn:
        try:
            # Ambil agenda pelatihan & tryout terdekat untuk widget kalender kanan
            cur.execute("""
                SELECT tanggal_waktu, nama_pelatihan, lokasi, 'Pelatihan' AS jenis
                FROM PELATIHAN
                ORDER BY tanggal_waktu ASC
                LIMIT 3
            """)
            data["agenda"] = cur.fetchall()

            if role_id == 1:  # ADMIN
                cur.execute("SELECT COUNT(*) FROM PENGGUNA WHERE role_id = 3 AND is_delete = TRUE")
                jml_anggota = cur.fetchone()[0]

                cur.execute("""
                    SELECT COUNT(*)
                    FROM PENDAFTARAN pd
                    JOIN PENGGUNA pg ON pd.pengguna_id = pg.pengguna_id
                    WHERE pd.status_pendaftaran = 'Diterima' AND pg.is_delete = TRUE
                """)
                pendaftar_ok = cur.fetchone()[0]

                cur.execute("""
                    SELECT COUNT(*)
                    FROM PENDAFTARAN pd
                    JOIN PENGGUNA pg ON pd.pengguna_id = pg.pengguna_id
                    WHERE pg.is_delete = TRUE
                """)
                total_pendaftar = cur.fetchone()[0] or 1

                cur.execute("SELECT COUNT(*) FROM PELATIHAN")
                jml_kelas = cur.fetchone()[0]

                # Saldo kas tetap menghitung transaksi lunas dari akun nonaktif (soft delete)
                cur.execute("""
                    SELECT COALESCE(SUM(CASE WHEN jenis_transaksi = 'Pemasukan' AND status_transaksi = 'Lunas' THEN nominal ELSE 0 END), 0) -
                           COALESCE(SUM(CASE WHEN jenis_transaksi = 'Pengeluaran' AND status_transaksi != 'Dibatalkan' THEN nominal ELSE 0 END), 0)
                    FROM UANG_KAS
                """)
                saldo_kas = cur.fetchone()[0]

                persen = round((pendaftar_ok / total_pendaftar) * 100)
                data["persen_utama"] = persen
                data["label_ring"] = "terverifikasi"
                data["hero_judul"] = "Manajemen komunitas berjalan teratur minggu ini"
                data["hero_sub"] = f"{persen}% pendaftaran pelatihan telah diverifikasi dan kas komunitas terpantau stabil."
                data["hero_stats"] = [
                    (jml_anggota, "anggota aktif"),
                    (jml_kelas, "kelas pelatihan"),
                    (f"{persen}%", "verifikasi")
                ]
                data["kpi"] = [
                    {"judul": "Total Anggota", "nilai": jml_anggota, "trend": "+12%", "naik": True, "highlight": False},
                    {"judul": "Kelas Pelatihan", "nilai": jml_kelas, "trend": "+8%", "naik": True, "highlight": False},
                    {"judul": "Saldo Kas SLC", "nilai": f"Rp {saldo_kas:,.0f}", "trend": "+5%", "naik": True, "highlight": True},
                    {"judul": "Pendaftar Diterima", "nilai": f"{pendaftar_ok}/{total_pendaftar}", "trend": "100%", "naik": True, "highlight": False},
                ]

            elif role_id == 2:  # PEMATERI
                cur.execute("SELECT COUNT(*) FROM MODUL")
                jml_modul = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM CHALLENGE_EVENT")
                jml_soal = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM TRYOUT_EVENT")
                jml_tryout = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM SUBMISSION_CTF WHERE is_correct = TRUE")
                total_solve = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM SUBMISSION_CTF")
                total_sub = cur.fetchone()[0] or 1

                persen = round((total_solve / total_sub) * 100)
                data["persen_utama"] = persen
                data["label_ring"] = "akurasi solve"
                data["hero_judul"] = "Bank soal dan modul siap digunakan peserta"
                data["hero_sub"] = f"{jml_soal} soal CTFd tersedia pada {jml_tryout} paket tryout dengan tingkat akurasi flag {persen}%."
                data["hero_stats"] = [
                    (jml_modul, "modul aktif"),
                    (jml_soal, "challenge CTF"),
                    (f"{persen}%", "solve rate")
                ]
                data["kpi"] = [
                    {"judul": "Total Modul", "nilai": jml_modul, "trend": "+10%", "naik": True, "highlight": False},
                    {"judul": "Paket Tryout", "nilai": jml_tryout, "trend": "+4%", "naik": True, "highlight": False},
                    {"judul": "Soal Challenge", "nilai": jml_soal, "trend": "+15%", "naik": True, "highlight": True},
                    {"judul": "Flag Benar", "nilai": total_solve, "trend": f"{persen}%", "naik": True, "highlight": False},
                ]

            elif role_id == 3:  # ANGGOTA
                cur.execute("SELECT COUNT(*) FROM PENDAFTARAN WHERE pengguna_id = %s", (pengguna_id,))
                kelas_diikuti = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM CHALLENGE_EVENT")
                total_soal = cur.fetchone()[0] or 1
                cur.execute("""
                    SELECT COUNT(DISTINCT c.challenge_id), COALESCE(SUM(DISTINCT c.poin), 0)
                    FROM SUBMISSION_CTF s
                    JOIN CHALLENGE_EVENT c ON s.challenge_id = c.challenge_id
                    JOIN TRYOUT_EVENT te ON c.tryout_id = te.tryout_id
                    JOIN PENDAFTARAN pd ON te.pelatih_id = pd.pelatihan_id
                    WHERE pd.pengguna_id = %s AND s.is_correct = TRUE
                """, (pengguna_id,))
                row_ctf = cur.fetchone()
                soal_solved, poin_ctf = row_ctf[0], row_ctf[1]

                cur.execute("""
                    SELECT COALESCE(ROUND(AVG(pw.nilai_writeup), 1), 0)
                    FROM PENILAIAN_WRITEUP pw
                    JOIN WRITE_UP w ON pw.writeup_id = w.writeup_id
                    JOIN PENDAFTARAN pd ON w.pelatihan_id = pd.pelatihan_id
                    WHERE pd.pengguna_id = %s
                """, (pengguna_id,))
                rata_wu = cur.fetchone()[0]

                cur.execute("""
                    SELECT COALESCE(status_kesiapan::TEXT, 'Belum Dievaluasi')
                    FROM EVALUASI_KESIAPAN
                    WHERE pengguna_id = %s
                    ORDER BY evaluasi_id DESC LIMIT 1
                """, (pengguna_id,))
                row_status = cur.fetchone()
                status_siap = row_status[0] if row_status else "Belum Dievaluasi"

                persen = min(100, round((soal_solved / total_soal) * 100))
                data["persen_utama"] = persen
                data["label_ring"] = "soal selesai"
                data["hero_judul"] = "Progres latihanmu meningkat minggu ini"
                data["hero_sub"] = f"Kamu telah menyelesaikan {persen}% tantangan CTF yang tersedia dengan status kesiapan: {status_siap}."
                data["hero_stats"] = [
                    (kelas_diikuti, "kelas diikuti"),
                    (soal_solved, "soal solved"),
                    (f"{rata_wu}", "rata write-up")
                ]
                data["kpi"] = [
                    {"judul": "Kelas Diikuti", "nilai": kelas_diikuti, "trend": "Aktif", "naik": True, "highlight": False},
                    {"judul": "Challenge Solved", "nilai": f"{soal_solved}/{total_soal}", "trend": f"{persen}%", "naik": True, "highlight": False},
                    {"judul": "Total Poin CTF", "nilai": poin_ctf, "trend": "+150", "naik": True, "highlight": True},
                    {"judul": "Rata Write-Up", "nilai": rata_wu, "trend": status_siap, "naik": True, "highlight": False},
                ]

            elif role_id == 4:  # PEMBIMBING
                cur.execute("SELECT COUNT(*) FROM WRITE_UP")
                total_wu = cur.fetchone()[0] or 1
                cur.execute("SELECT COUNT(DISTINCT writeup_id) FROM PENILAIAN_WRITEUP")
                wu_dinilai = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM PENGGUNA WHERE role_id = 3 AND is_delete = TRUE")
                jml_anggota = cur.fetchone()[0]
                cur.execute("""
                    SELECT COUNT(*) FROM (
                        SELECT DISTINCT ON (ek.pengguna_id) ek.status_kesiapan
                        FROM EVALUASI_KESIAPAN ek
                        JOIN PENGGUNA u ON ek.pengguna_id = u.pengguna_id
                        WHERE u.role_id = 3 AND u.is_delete = TRUE
                        ORDER BY ek.pengguna_id, ek.evaluasi_id DESC
                    ) latest WHERE status_kesiapan = 'Siap Lomba'
                """)
                siap_lomba = cur.fetchone()[0]

                persen = round((wu_dinilai / total_wu) * 100)
                data["persen_utama"] = persen
                data["label_ring"] = "wu dinilai"
                data["hero_judul"] = "Evaluasi kesiapan peserta berjalan lancar"
                data["hero_sub"] = f"{persen}% dokumen write-up telah dinilai dan {siap_lomba} anggota berstatus Siap Lomba."
                data["hero_stats"] = [
                    (wu_dinilai, "wu dinilai"),
                    (total_wu - wu_dinilai, "menunggu nilai"),
                    (f"{siap_lomba}/{jml_anggota}", "siap lomba")
                ]
                data["kpi"] = [
                    {"judul": "Total Anggota", "nilai": jml_anggota, "trend": "Aktif", "naik": True, "highlight": False},
                    {"judul": "Write-Up Dinilai", "nilai": f"{wu_dinilai}/{total_wu}", "trend": f"{persen}%", "naik": True, "highlight": False},
                    {"judul": "Siap Lomba", "nilai": siap_lomba, "trend": "+2", "naik": True, "highlight": True},
                    {"judul": "Belum Dinilai", "nilai": max(0, total_wu - wu_dinilai), "trend": "Antrean", "naik": False, "highlight": False},
                ]
        except Exception:
            pass
        finally:
            cur.close()
            conn.close()

    return render_template("dashboard.html", data=data)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9090, debug=True)
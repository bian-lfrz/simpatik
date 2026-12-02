from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import connectDB

writeup_bp = Blueprint("writeup", __name__, url_prefix="/writeup")

STATUS_KESIAPAN_ENUM = ["Belum Siap", "Perlu Pendalaman", "Siap Lomba"]


def cek_login():
    return "pengguna_id" in session


@writeup_bp.route("/", methods=["GET", "POST"])
def index():
    if not cek_login() or session.get("role_id") not in [3, 4]:
        flash("Halaman ini hanya untuk Anggota dan Pembimbing!", "danger")
        return redirect(url_for("dashboard"))

    role_id = session.get("role_id")
    pengguna_id = session.get("pengguna_id")
    username = session.get("username", "")

    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("dashboard"))

    try:
        pelatihan_id = request.args.get("pelatihan_id", type=int) or request.form.get("pelatihan_id", type=int)

        if request.method == "POST" and role_id == 3:
            if not pelatihan_id:
                flash("Pilih kelas pelatihan terlebih dahulu!", "warning")
                return redirect(url_for("writeup.index"))

            cur.execute(
                """
                SELECT pendaftaran_id FROM PENDAFTARAN
                WHERE pengguna_id = %s AND pelatihan_id = %s AND status_pendaftaran = 'Diterima'
                """,
                (pengguna_id, pelatihan_id)
            )
            if not cur.fetchone():
                flash("Anda belum terdaftar atau belum diterima pada kelas pelatihan ini!", "danger")
                return redirect(url_for("writeup.index"))

            judul_writeup = request.form["judul_writeup"].strip()
            link_dokumen = request.form["link_dokumen"].strip()

            cur.execute(
                """
                INSERT INTO WRITE_UP (judul, link_dokumentasi, tanggal_submit, pelatihan_id, username)
                VALUES (%s, %s, NOW(), %s, %s)
                """,
                (judul_writeup, link_dokumen, pelatihan_id, username)
            )
            conn.commit()
            flash("Write-Up berhasil dikirim untuk diperiksa Pembimbing!", "success")
            return redirect(url_for("writeup.index", pelatihan_id=pelatihan_id))

        # Tahap 1: Belum memilih kelas -> tampilkan daftar kelas
        if not pelatihan_id:
            if role_id == 3:
                cur.execute(
                    """
                    SELECT pl.pelatihan_id, pl.nama_pelatihan, pl.tanggal_waktu, pl.lokasi, pl.deskripsi,
                           COUNT(DISTINCT CASE WHEN w.username = %s THEN w.writeup_id END) AS jml_wu,
                           COUNT(DISTINCT CASE WHEN w.username = %s THEN pw.writeup_id END) AS jml_dinilai,
                           COUNT(DISTINCT pd.pengguna_id) AS jml_peserta
                    FROM PELATIHAN pl
                    JOIN PENDAFTARAN pd ON pl.pelatihan_id = pd.pelatihan_id
                    LEFT JOIN WRITE_UP w ON pl.pelatihan_id = w.pelatihan_id
                    LEFT JOIN PENILAIAN_WRITEUP pw ON w.writeup_id = pw.writeup_id
                    WHERE pd.pengguna_id = %s AND pd.status_pendaftaran = 'Diterima'
                    GROUP BY pl.pelatihan_id, pl.nama_pelatihan, pl.tanggal_waktu, pl.lokasi, pl.deskripsi
                    ORDER BY pl.tanggal_waktu DESC
                    """,
                    (username, username, pengguna_id)
                )
            else:
                cur.execute(
                    """
                    SELECT pl.pelatihan_id, pl.nama_pelatihan, pl.tanggal_waktu, pl.lokasi, pl.deskripsi,
                           COUNT(DISTINCT CASE WHEN u_wu.is_delete = TRUE THEN w.writeup_id END) AS jml_wu,
                           COUNT(DISTINCT CASE WHEN u_wu.is_delete = TRUE THEN pw.writeup_id END) AS jml_dinilai,
                           COUNT(DISTINCT CASE WHEN pd.status_pendaftaran = 'Diterima' AND u.is_delete = TRUE THEN pd.pengguna_id END) AS jml_peserta
                    FROM PELATIHAN pl
                    LEFT JOIN WRITE_UP w ON pl.pelatihan_id = w.pelatihan_id
                    LEFT JOIN PENGGUNA u_wu ON w.username = u_wu.username
                    LEFT JOIN PENILAIAN_WRITEUP pw ON w.writeup_id = pw.writeup_id
                    LEFT JOIN PENDAFTARAN pd ON pl.pelatihan_id = pd.pelatihan_id
                    LEFT JOIN PENGGUNA u ON pd.pengguna_id = u.pengguna_id
                    GROUP BY pl.pelatihan_id, pl.nama_pelatihan, pl.tanggal_waktu, pl.lokasi, pl.deskripsi
                    ORDER BY pl.tanggal_waktu DESC
                    """
                )
            daftar_kelas = cur.fetchall()

            return render_template(
                "writeup/index.html",
                daftar_kelas=daftar_kelas,
                kelas_terpilih=None,
                peserta_kelas=[],
                daftar_writeup=[],
                q="",
                urut="terbaru"
            )

        # Tahap 2: Kelas dipilih -> tampilkan daftar write-up per kelas
        cur.execute(
            """
            SELECT pelatihan_id, nama_pelatihan, tanggal_waktu, lokasi, deskripsi
            FROM PELATIHAN
            WHERE pelatihan_id = %s
            """,
            (pelatihan_id,)
        )
        kelas_terpilih = cur.fetchone()
        if not kelas_terpilih:
            flash("Kelas pelatihan tidak ditemukan!", "warning")
            return redirect(url_for("writeup.index"))

        if role_id == 3:
            cur.execute(
                """
                SELECT pendaftaran_id FROM PENDAFTARAN
                WHERE pengguna_id = %s AND pelatihan_id = %s AND status_pendaftaran = 'Diterima'
                """,
                (pengguna_id, pelatihan_id)
            )
            if not cur.fetchone():
                flash("Anda belum terdaftar atau belum diterima pada kelas pelatihan ini.", "warning")
                return redirect(url_for("writeup.index"))

        cur.execute(
            """
            SELECT DISTINCT u.pengguna_id, u.nama_lengkap, u.username
            FROM PENDAFTARAN pd
            JOIN PENGGUNA u ON pd.pengguna_id = u.pengguna_id
            WHERE pd.pelatihan_id = %s AND pd.status_pendaftaran = 'Diterima' AND u.is_delete = TRUE
            ORDER BY u.nama_lengkap ASC
            """,
            (pelatihan_id,)
        )
        peserta_kelas = cur.fetchall()

        q = request.args.get("q", "").strip()
        urut = request.args.get("urut", "terbaru")

        opsi_urut = {
            "terbaru": "w.tanggal_submit DESC",
            "terlama": "w.tanggal_submit ASC",
            "skor_desc": "skor DESC NULLS LAST, w.tanggal_submit DESC",
            "skor_asc": "skor ASC NULLS LAST, w.tanggal_submit DESC",
            "judul_asc": "w.judul ASC"
        }
        order_sql = opsi_urut.get(urut, "w.tanggal_submit DESC")

        conditions = ["w.pelatihan_id = %s", "u.is_delete = TRUE"]
        params = [pelatihan_id]

        # Anggota hanya melihat Write-Up miliknya sendiri
        if role_id == 3:
            conditions.append("w.username = %s")
            params.append(username)

        if q:
            conditions.append(
                "(w.judul ILIKE %s OR COALESCE(p.catatan_evaluasi, '') ILIKE %s OR u.nama_lengkap ILIKE %s OR u.username ILIKE %s)"
            )
            params.extend([f"%{q}%", f"%{q}%", f"%{q}%", f"%{q}%"])

        where_sql = "WHERE " + " AND ".join(conditions)
        cur.execute(
            f"""
            SELECT w.writeup_id,
                   w.judul AS judul_writeup,
                   w.link_dokumentasi AS link_dokumen,
                   w.tanggal_submit,
                   p.nilai_writeup AS skor,
                   p.catatan_evaluasi AS komentar,
                   p.tanggal_nilai AS tanggal_nilai,
                   u.nama_lengkap,
                   u.username
            FROM WRITE_UP w
            JOIN PENGGUNA u ON w.username = u.username
            LEFT JOIN PENILAIAN_WRITEUP p ON w.writeup_id = p.writeup_id
            {where_sql}
            ORDER BY {order_sql}
            """,
            tuple(params)
        )
        daftar_writeup = cur.fetchall()

        return render_template(
            "writeup/index.html",
            daftar_kelas=[],
            kelas_terpilih=kelas_terpilih,
            peserta_kelas=peserta_kelas,
            daftar_writeup=daftar_writeup,
            q=q,
            urut=urut
        )

    except Exception as e:
        conn.rollback()
        flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("dashboard"))
    finally:
        cur.close()
        conn.close()


@writeup_bp.route("/periksa/<int:writeup_id>", methods=["GET"])
def periksa(writeup_id):
    if not cek_login() or session.get("role_id") not in [3, 4]:
        flash("Halaman ini hanya untuk Anggota dan Pembimbing!", "danger")
        return redirect(url_for("dashboard"))

    role_id = session.get("role_id")
    pengguna_id = session.get("pengguna_id")
    username = session.get("username", "")

    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("writeup.index"))

    try:
        cur.execute(
            """
            SELECT w.writeup_id,
                   w.judul,
                   w.link_dokumentasi,
                   w.tanggal_submit,
                   w.pelatihan_id,
                   pl.nama_pelatihan,
                   pl.tanggal_waktu,
                   pl.lokasi,
                   p.nilai_writeup AS skor,
                   p.catatan_evaluasi AS komentar,
                   p.tanggal_nilai AS tanggal_nilai,
                   u.nama_lengkap,
                   u.username
            FROM WRITE_UP w
            JOIN PELATIHAN pl ON w.pelatihan_id = pl.pelatihan_id
            JOIN PENGGUNA u ON w.username = u.username
            LEFT JOIN PENILAIAN_WRITEUP p ON w.writeup_id = p.writeup_id
            WHERE w.writeup_id = %s
            """,
            (writeup_id,)
        )
        item = cur.fetchone()
        if not item:
            flash("Dokumen Write-Up tidak ditemukan!", "warning")
            return redirect(url_for("writeup.index"))

        if role_id == 3:
            cur.execute(
                """
                SELECT pendaftaran_id FROM PENDAFTARAN
                WHERE pengguna_id = %s AND pelatihan_id = %s AND status_pendaftaran = 'Diterima'
                """,
                (pengguna_id, item[4])
            )
            if not cur.fetchone() or item[12] != username:
                flash("Anda tidak memiliki akses ke dokumen Write-Up ini!", "danger")
                return redirect(url_for("writeup.index"))

        cur.execute(
            """
            SELECT DISTINCT u.pengguna_id, u.nama_lengkap, u.username
            FROM PENDAFTARAN pd
            JOIN PENGGUNA u ON pd.pengguna_id = u.pengguna_id
            WHERE pd.pelatihan_id = %s AND pd.status_pendaftaran = 'Diterima' AND u.is_delete = TRUE
            ORDER BY u.nama_lengkap ASC
            """,
            (item[4],)
        )
        peserta_kelas = cur.fetchall()

        return render_template("writeup/periksa.html", item=item, peserta_kelas=peserta_kelas)

    except Exception as e:
        flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("writeup.index"))
    finally:
        cur.close()
        conn.close()


@writeup_bp.route("/nilai/<int:writeup_id>", methods=["POST"])
def nilai_writeup(writeup_id):
    if not cek_login() or session.get("role_id") != 4:
        flash("Hanya Pembimbing yang dapat menilai Write-Up!", "danger")
        return redirect(url_for("writeup.index"))

    skor = request.form["skor"]
    komentar = request.form["komentar"].strip()
    pelatihan_id = request.form.get("pelatihan_id", type=int)
    redirect_to = request.form.get("redirect_to", "").strip()

    conn, cur = connectDB()
    try:
        cur.execute("SELECT penilaian_id FROM PENILAIAN_WRITEUP WHERE writeup_id = %s", (writeup_id,))
        sudah_dinilai = cur.fetchone()

        if sudah_dinilai:
            cur.execute(
                """
                UPDATE PENILAIAN_WRITEUP
                SET nilai_writeup = %s, catatan_evaluasi = %s, tanggal_nilai = NOW()
                WHERE writeup_id = %s
                """,
                (skor, komentar, writeup_id)
            )
        else:
            cur.execute(
                """
                INSERT INTO PENILAIAN_WRITEUP (writeup_id, nilai_writeup, catatan_evaluasi, tanggal_nilai)
                VALUES (%s, %s, %s, NOW())
                """,
                (writeup_id, skor, komentar)
            )

        conn.commit()
        flash("Penilaian & komentar Write-Up berhasil disimpan!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Gagal menyimpan penilaian: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    if redirect_to == "periksa":
        return redirect(url_for("writeup.periksa", writeup_id=writeup_id))
    return redirect(url_for("writeup.index", pelatihan_id=pelatihan_id) if pelatihan_id else url_for("writeup.index"))


@writeup_bp.route("/hapus/<int:writeup_id>")
def hapus_writeup(writeup_id):
    if not cek_login() or session.get("role_id") != 3:
        flash("Akses ditolak!", "danger")
        return redirect(url_for("writeup.index"))

    username = session.get("username", "")
    pelatihan_id = request.args.get("pelatihan_id", type=int)
    conn, cur = connectDB()
    try:
        cur.execute("SELECT penilaian_id FROM PENILAIAN_WRITEUP WHERE writeup_id = %s", (writeup_id,))
        if cur.fetchone():
            flash("Write-Up yang sudah dinilai tidak dapat dihapus!", "warning")
            return redirect(url_for("writeup.index", pelatihan_id=pelatihan_id) if pelatihan_id else url_for("writeup.index"))

        cur.execute(
            """
            DELETE FROM WRITE_UP
            WHERE writeup_id = %s AND username = %s
            """,
            (writeup_id, username)
        )
        conn.commit()
        flash("Write-Up berhasil dihapus.", "info")
    except Exception as e:
        conn.rollback()
        flash(f"Gagal menghapus Write-Up: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("writeup.index", pelatihan_id=pelatihan_id) if pelatihan_id else url_for("writeup.index"))


@writeup_bp.route("/evaluasi", methods=["GET", "POST"])
def evaluasi():
    if not cek_login() or session.get("role_id") not in [3, 4]:
        flash("Akses ditolak!", "danger")
        return redirect(url_for("dashboard"))

    role_id = session.get("role_id")
    pengguna_id = session.get("pengguna_id")

    conn, cur = connectDB()
    try:
        if request.method == "POST" and role_id == 4:
            anggota_id = request.form["anggota_id"]
            status_kesiapan = request.form["status_kesiapan"].strip()
            catatan_evaluasi = request.form["catatan_evaluasi"].strip()

            if status_kesiapan not in STATUS_KESIAPAN_ENUM:
                flash("Status kesiapan tidak valid!", "warning")
                return redirect(url_for("writeup.evaluasi"))

            cur.execute(
                """
                INSERT INTO EVALUASI_KESIAPAN
                    (status_kesiapan, catatan_rekomendasi, tanggal_evaluasi, pengguna_id)
                VALUES (%s, %s, NOW(), %s)
                """,
                (status_kesiapan, catatan_evaluasi, anggota_id)
            )
            conn.commit()
            flash("Evaluasi perkembangan anggota berhasil disimpan!", "success")
            return redirect(url_for("writeup.evaluasi"))

        q = request.args.get("q", "").strip()
        status_filter = request.args.get("status", "").strip()
        urut = request.args.get("urut", "ctf_desc")

        opsi_urut = {
            "ctf_desc": "total_poin_ctf DESC, rata_writeup DESC, u.nama_lengkap ASC",
            "writeup_desc": "rata_writeup DESC, total_poin_ctf DESC, u.nama_lengkap ASC",
            "latihan_desc": "rata_latihan DESC, total_poin_ctf DESC, u.nama_lengkap ASC",
            "nama_asc": "u.nama_lengkap ASC",
            "nama_desc": "u.nama_lengkap DESC"
        }
        order_sql = opsi_urut.get(urut, "total_poin_ctf DESC, rata_writeup DESC, u.nama_lengkap ASC")

        conditions = ["u.role_id = 3", "u.is_delete = TRUE"]
        params = []

        if role_id == 3:
            conditions.append("u.pengguna_id = %s")
            params.append(pengguna_id)
        if q:
            conditions.append("(u.nama_lengkap ILIKE %s OR u.username ILIKE %s)")
            params.extend([f"%{q}%", f"%{q}%"])
        if status_filter:
            conditions.append("""
                COALESCE((
                    SELECT ek.status_kesiapan::TEXT
                    FROM EVALUASI_KESIAPAN ek
                    WHERE ek.pengguna_id = u.pengguna_id
                    ORDER BY ek.evaluasi_id DESC
                    LIMIT 1
                ), 'Belum Dievaluasi') = %s
            """)
            params.append(status_filter)

        where_sql = "WHERE " + " AND ".join(conditions)
        cur.execute(
            f"""
            SELECT
                u.pengguna_id,
                u.nama_lengkap,
                u.username,
                COALESCE((
                    SELECT ROUND(AVG(pg.nilai), 2)
                    FROM PENGUMPULAN pg
                    WHERE pg.username = u.username
                ), 0) AS rata_latihan,
                COALESCE((
                    SELECT SUM(solved.poin)
                    FROM (
                        SELECT DISTINCT c.challenge_id, c.poin
                        FROM SUBMISSION_CTF s
                        JOIN CHALLENGE_EVENT c ON s.challenge_id = c.challenge_id
                        WHERE s.username = u.username AND s.is_correct = TRUE
                    ) solved
                ), 0) AS total_poin_ctf,
                COALESCE((
                    SELECT ROUND(AVG(pw.nilai_writeup), 2)
                    FROM PENILAIAN_WRITEUP pw
                    JOIN WRITE_UP w ON pw.writeup_id = w.writeup_id
                    WHERE w.username = u.username
                ), 0) AS rata_writeup,
                COALESCE((
                    SELECT ek.status_kesiapan::TEXT
                    FROM EVALUASI_KESIAPAN ek
                    WHERE ek.pengguna_id = u.pengguna_id
                    ORDER BY ek.evaluasi_id DESC
                    LIMIT 1
                ), 'Belum Dievaluasi') AS status_kesiapan,
                COALESCE((
                    SELECT ek.catatan_rekomendasi
                    FROM EVALUASI_KESIAPAN ek
                    WHERE ek.pengguna_id = u.pengguna_id
                    ORDER BY ek.evaluasi_id DESC
                    LIMIT 1
                ), '-') AS catatan_evaluasi
            FROM PENGGUNA u
            {where_sql}
            GROUP BY u.pengguna_id, u.nama_lengkap, u.username
            ORDER BY {order_sql}
            """,
            tuple(params)
        )
        rekap_anggota = cur.fetchall()

        return render_template(
            "writeup/evaluasi.html",
            rekap_anggota=rekap_anggota,
            q=q,
            status_filter=status_filter,
            urut=urut
        )

    except Exception as e:
        conn.rollback()
        flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("dashboard"))
    finally:
        cur.close()
        conn.close()
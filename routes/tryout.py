from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import connectDB

tryout_bp = Blueprint("tryout", __name__, url_prefix="/tryout")

KATEGORI_ENUM = [
    "Networking",
    "Linux",
    "System Administration",
    "Web Exploitation",
    "Cryptography",
    "Forensics",
    "Reverse Engineering",
    "Binary Exploitation",
    "OSINT"
]


def cek_login():
    return "pengguna_id" in session


@tryout_bp.route("/", methods=["GET", "POST"])
def index():
    if not cek_login() or session.get("role_id") not in [2, 3, 4]:
        flash("Halaman ini untuk Pemateri, Anggota, dan Pembimbing!", "danger")
        return redirect(url_for("dashboard"))

    role_id = session.get("role_id")
    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("dashboard"))

    try:
        if request.method == "POST":
            if role_id != 2:
                flash("Hanya Pemateri yang dapat membuat jadwal Tryout!", "danger")
                return redirect(url_for("tryout.index"))

            judul_tryout = request.form["judul_tryout"].strip()
            waktu_mulai = request.form["waktu_mulai"]
            waktu_selesai = request.form["waktu_selesai"]
            deskripsi = request.form["deskripsi"].strip()
            pelatih_id = request.form["pelatih_id"]

            if waktu_selesai <= waktu_mulai:
                flash("Waktu selesai harus lebih akhir daripada waktu mulai!", "warning")
                return redirect(url_for("tryout.index"))

            cur.execute(
                """
                INSERT INTO TRYOUT_EVENT (judul_tryout, waktu_mulai, waktu_selesai, deskripsi, pelatih_id)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (judul_tryout, waktu_mulai, waktu_selesai, deskripsi, pelatih_id)
            )
            conn.commit()
            flash("Event Tryout berhasil dibuat!", "success")
            return redirect(url_for("tryout.index"))

        q = request.args.get("q", "").strip()
        urut = request.args.get("urut", "terbaru")

        opsi_urut = {
            "terbaru": "t.waktu_mulai DESC",
            "terlama": "t.waktu_mulai ASC",
            "judul_asc": "t.judul_tryout ASC",
            "judul_desc": "t.judul_tryout DESC"
        }
        order_sql = opsi_urut.get(urut, "t.waktu_mulai DESC")

        if q:
            cur.execute(
                f"""
                SELECT t.tryout_id, t.judul_tryout, t.waktu_mulai, t.waktu_selesai, t.deskripsi, p.nama_pelatihan
                FROM TRYOUT_EVENT t
                JOIN PELATIHAN p ON t.pelatih_id = p.pelatihan_id
                WHERE t.judul_tryout ILIKE %s OR p.nama_pelatihan ILIKE %s OR t.deskripsi ILIKE %s
                ORDER BY {order_sql}
                """,
                (f"%{q}%", f"%{q}%", f"%{q}%")
            )
        else:
            cur.execute(
                f"""
                SELECT t.tryout_id, t.judul_tryout, t.waktu_mulai, t.waktu_selesai, t.deskripsi, p.nama_pelatihan
                FROM TRYOUT_EVENT t
                JOIN PELATIHAN p ON t.pelatih_id = p.pelatihan_id
                ORDER BY {order_sql}
                """
            )
        daftar_tryout = cur.fetchall()

        cur.execute("SELECT pelatihan_id, nama_pelatihan FROM PELATIHAN ORDER BY tanggal_waktu DESC")
        daftar_pelatihan = cur.fetchall()

        return render_template(
            "tryout/index.html",
            daftar_tryout=daftar_tryout,
            daftar_pelatihan=daftar_pelatihan,
            q=q,
            urut=urut
        )

    except Exception as e:
        conn.rollback()
        if "chk_waktu_tryout" in str(e):
            flash("Waktu selesai harus lebih akhir daripada waktu mulai!", "warning")
        else:
            flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("dashboard"))
    finally:
        cur.close()
        conn.close()


@tryout_bp.route("/hapus/<int:id>")
def hapus_tryout(id):
    if not cek_login() or session.get("role_id") != 2:
        flash("Akses ditolak!", "danger")
        return redirect(url_for("tryout.index"))

    conn, cur = connectDB()
    try:
        cur.execute("DELETE FROM TRYOUT_EVENT WHERE tryout_id = %s", (id,))
        conn.commit()
        flash("Event Tryout beserta seluruh soal terkait berhasil dihapus.", "info")
    except Exception as e:
        conn.rollback()
        flash(f"Gagal menghapus Tryout: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("tryout.index"))


@tryout_bp.route("/detail/<int:tryout_id>", methods=["GET", "POST"])
def detail(tryout_id):
    if not cek_login() or session.get("role_id") not in [2, 3, 4]:
        flash("Akses ditolak!", "danger")
        return redirect(url_for("dashboard"))

    role_id = session.get("role_id")
    username = session.get("username", "")

    conn, cur = connectDB()
    try:
        if request.method == "POST" and role_id == 2:
            judul = request.form["judul"].strip()
            kategori = request.form["kategori"].strip()
            deskripsi = request.form["deskripsi"].strip()
            flags = request.form["flags"].strip()
            poin = request.form["poin"]
            link_attachment = request.form["link_attachment"].strip() or "-"
            hint = request.form.get("hint", "").strip() or None

            if kategori not in KATEGORI_ENUM:
                flash("Kategori soal tidak valid! Pilih kategori sesuai daftar yang tersedia.", "warning")
                return redirect(url_for("tryout.detail", tryout_id=tryout_id))

            cur.execute(
                """
                INSERT INTO CHALLENGE_EVENT (judul, kategori, deskripsi, flags, poin, link_attachment, hint, tryout_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (judul, kategori, deskripsi, flags, poin, link_attachment, hint, tryout_id)
            )
            conn.commit()
            flash("Soal Tryout berhasil ditambahkan!", "success")
            return redirect(url_for("tryout.detail", tryout_id=tryout_id))

        cur.execute(
            """
            SELECT t.tryout_id, t.judul_tryout, t.waktu_mulai, t.waktu_selesai, t.deskripsi, p.nama_pelatihan
            FROM TRYOUT_EVENT t
            JOIN PELATIHAN p ON t.pelatih_id = p.pelatihan_id
            WHERE t.tryout_id = %s
            """,
            (tryout_id,)
        )
        tryout = cur.fetchone()
        if not tryout:
            flash("Tryout tidak ditemukan!", "warning")
            return redirect(url_for("tryout.index"))

        cur.execute(
            "SELECT DISTINCT kategori::TEXT FROM CHALLENGE_EVENT WHERE tryout_id = %s ORDER BY kategori::TEXT ASC",
            (tryout_id,)
        )
        kategori_list = [row[0] for row in cur.fetchall()]

        q = request.args.get("q", "").strip()
        kategori_filter = request.args.get("kategori", "").strip()
        urut = request.args.get("urut", "default")

        opsi_urut = {
            "default": "c.kategori::TEXT ASC, c.poin ASC, c.challenge_id ASC",
            "poin_asc": "c.poin ASC, c.challenge_id ASC",
            "poin_desc": "c.poin DESC, c.challenge_id ASC",
            "solves_desc": "total_solves DESC, c.poin ASC",
            "judul_asc": "c.judul ASC"
        }
        order_sql = opsi_urut.get(urut, "c.kategori::TEXT ASC, c.poin ASC, c.challenge_id ASC")

        conditions = ["c.tryout_id = %s"]
        params = [tryout_id]

        if q:
            conditions.append("(c.judul ILIKE %s OR c.deskripsi ILIKE %s OR c.kategori::TEXT ILIKE %s)")
            params.extend([f"%{q}%", f"%{q}%", f"%{q}%"])
        if kategori_filter and kategori_filter in KATEGORI_ENUM:
            conditions.append("c.kategori = %s")
            params.append(kategori_filter)

        where_sql = "WHERE " + " AND ".join(conditions)
        cur.execute(
            f"""
            SELECT c.challenge_id, c.judul, c.kategori::TEXT, c.deskripsi, c.flags, c.poin,
                   c.link_attachment, c.hint,
                   COUNT(DISTINCT CASE WHEN s.is_correct = TRUE AND u_s.is_delete = TRUE THEN s.username END) AS total_solves
            FROM CHALLENGE_EVENT c
            LEFT JOIN SUBMISSION_CTF s ON c.challenge_id = s.challenge_id
            LEFT JOIN PENGGUNA u_s ON s.username = u_s.username
            {where_sql}
            GROUP BY c.challenge_id, c.judul, c.kategori, c.deskripsi, c.flags, c.poin, c.link_attachment, c.hint
            ORDER BY {order_sql}
            """,
            tuple(params)
        )
        daftar_soal = cur.fetchall()

        solved_ids = []
        if role_id == 3:
            cur.execute(
                """
                SELECT DISTINCT s.challenge_id
                FROM SUBMISSION_CTF s
                JOIN CHALLENGE_EVENT c ON s.challenge_id = c.challenge_id
                WHERE c.tryout_id = %s AND s.username = %s AND s.is_correct = TRUE
                """,
                (tryout_id, username)
            )
            solved_ids = [row[0] for row in cur.fetchall()]

        if role_id == 3:
            cur.execute(
                """
                SELECT s.submission_id, c.judul, s.submitted_flag, s.is_correct, s.waktu_submit, c.poin
                FROM SUBMISSION_CTF s
                JOIN CHALLENGE_EVENT c ON s.challenge_id = c.challenge_id
                WHERE c.tryout_id = %s AND s.username = %s
                ORDER BY s.waktu_submit DESC
                """,
                (tryout_id, username)
            )
        else:
            cur.execute(
                """
                SELECT s.submission_id, c.judul, s.submitted_flag, s.is_correct, s.waktu_submit, c.poin,
                       u.nama_lengkap
                FROM SUBMISSION_CTF s
                JOIN CHALLENGE_EVENT c ON s.challenge_id = c.challenge_id
                JOIN PENGGUNA u ON s.username = u.username
                WHERE c.tryout_id = %s AND u.is_delete = TRUE
                ORDER BY s.waktu_submit DESC
                """,
                (tryout_id,)
            )
        riwayat_submit = cur.fetchall()

        return render_template(
            "tryout/detail.html",
            tryout=tryout,
            daftar_soal=daftar_soal,
            kategori_list=kategori_list,
            kategori_enum=KATEGORI_ENUM,
            solved_ids=solved_ids,
            riwayat_submit=riwayat_submit,
            q=q,
            kategori_filter=kategori_filter,
            urut=urut
        )

    except Exception as e:
        conn.rollback()
        flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("tryout.index"))
    finally:
        cur.close()
        conn.close()


@tryout_bp.route("/submit-flag/<int:challenge_id>", methods=["POST"])
def submit_flag(challenge_id):
    if not cek_login() or session.get("role_id") != 3:
        flash("Hanya Anggota yang dapat mengirimkan flag!", "danger")
        return redirect(url_for("tryout.index"))

    username = session.get("username", "")
    tryout_id = request.form["tryout_id"]
    submitted_flag = request.form["submitted_flag"].strip()

    conn, cur = connectDB()
    try:
        cur.execute(
            """
            SELECT submission_id
            FROM SUBMISSION_CTF
            WHERE challenge_id = %s AND username = %s AND is_correct = TRUE
            """,
            (challenge_id, username)
        )
        if cur.fetchone():
            flash("Anda sudah berhasil memecahkan soal ini sebelumnya!", "info")
            return redirect(url_for("tryout.detail", tryout_id=tryout_id))

        cur.execute("SELECT flags, poin FROM CHALLENGE_EVENT WHERE challenge_id = %s", (challenge_id,))
        soal = cur.fetchone()
        if not soal:
            flash("Soal tidak ditemukan!", "warning")
            return redirect(url_for("tryout.detail", tryout_id=tryout_id))

        is_correct = (submitted_flag == soal[0])

        cur.execute(
            """
            INSERT INTO SUBMISSION_CTF (submitted_flag, is_correct, waktu_submit, challenge_id, username)
            VALUES (%s, %s, NOW(), %s, %s)
            """,
            (submitted_flag, is_correct, challenge_id, username)
        )
        conn.commit()

        if is_correct:
            flash(f"Flag BENAR! Anda mendapatkan +{soal[1]} poin.", "success")
        else:
            flash("Flag SALAH! Silakan coba analisis lagi.", "danger")

    except Exception as e:
        conn.rollback()
        flash(f"Gagal mengirim flag: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("tryout.detail", tryout_id=tryout_id))


@tryout_bp.route("/soal/edit/<int:challenge_id>", methods=["GET", "POST"])
def edit_soal(challenge_id):
    if not cek_login() or session.get("role_id") != 2:
        flash("Akses ditolak!", "danger")
        return redirect(url_for("tryout.index"))

    conn, cur = connectDB()
    try:
        if request.method == "POST":
            judul = request.form["judul"].strip()
            kategori = request.form["kategori"].strip()
            deskripsi = request.form["deskripsi"].strip()
            flags = request.form["flags"].strip()
            poin = request.form["poin"]
            link_attachment = request.form["link_attachment"].strip() or "-"
            hint = request.form.get("hint", "").strip() or None
            tryout_id = request.form["tryout_id"]

            if kategori not in KATEGORI_ENUM:
                flash("Kategori soal tidak valid! Pilih kategori sesuai daftar yang tersedia.", "warning")
                return redirect(url_for("tryout.edit_soal", challenge_id=challenge_id))

            cur.execute(
                """
                UPDATE CHALLENGE_EVENT
                SET judul = %s, kategori = %s, deskripsi = %s, flags = %s, poin = %s, link_attachment = %s, hint = %s
                WHERE challenge_id = %s
                """,
                (judul, kategori, deskripsi, flags, poin, link_attachment, hint, challenge_id)
            )
            conn.commit()
            flash("Soal berhasil diperbarui!", "success")
            return redirect(url_for("tryout.detail", tryout_id=tryout_id))

        cur.execute(
            """
            SELECT challenge_id, judul, kategori::TEXT, deskripsi, flags, poin, link_attachment, tryout_id, hint
            FROM CHALLENGE_EVENT
            WHERE challenge_id = %s
            """,
            (challenge_id,)
        )
        soal = cur.fetchone()
        if not soal:
            flash("Soal tidak ditemukan!", "warning")
            return redirect(url_for("tryout.index"))

        return render_template("tryout/edit_soal.html", soal=soal, kategori_enum=KATEGORI_ENUM)

    except Exception as e:
        conn.rollback()
        flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("tryout.index"))
    finally:
        cur.close()
        conn.close()


@tryout_bp.route("/soal/hapus/<int:challenge_id>/<int:tryout_id>")
def hapus_soal(challenge_id, tryout_id):
    if not cek_login() or session.get("role_id") != 2:
        flash("Akses ditolak!", "danger")
        return redirect(url_for("tryout.index"))

    conn, cur = connectDB()
    try:
        cur.execute("DELETE FROM CHALLENGE_EVENT WHERE challenge_id = %s", (challenge_id,))
        conn.commit()
        flash("Soal berhasil dihapus.", "info")
    except Exception as e:
        conn.rollback()
        flash(f"Gagal menghapus soal: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("tryout.detail", tryout_id=tryout_id))


@tryout_bp.route("/leaderboard")
def leaderboard():
    if not cek_login():
        return redirect(url_for("auth.login"))

    conn, cur = connectDB()
    try:
        q = request.args.get("q", "").strip()
        urut = request.args.get("urut", "poin_desc")

        opsi_urut = {
            "poin_desc": "total_poin DESC, jumlah_solve DESC, u.nama_lengkap ASC",
            "poin_asc": "total_poin ASC, jumlah_solve ASC, u.nama_lengkap ASC",
            "solve_desc": "jumlah_solve DESC, total_poin DESC",
            "nama_asc": "u.nama_lengkap ASC"
        }
        order_sql = opsi_urut.get(urut, "total_poin DESC, jumlah_solve DESC, u.nama_lengkap ASC")

        conditions = ["u.role_id = 3", "u.is_delete = TRUE"]
        params = []
        if q:
            conditions.append("(u.nama_lengkap ILIKE %s OR u.username ILIKE %s)")
            params.extend([f"%{q}%", f"%{q}%"])

        where_sql = "WHERE " + " AND ".join(conditions)
        cur.execute(
            f"""
            SELECT u.pengguna_id, u.nama_lengkap, u.username,
                   COALESCE((
                       SELECT SUM(solved.poin)
                       FROM (
                           SELECT DISTINCT c.challenge_id, c.poin
                           FROM SUBMISSION_CTF s
                           JOIN CHALLENGE_EVENT c ON s.challenge_id = c.challenge_id
                           WHERE s.username = u.username AND s.is_correct = TRUE
                       ) solved
                   ), 0) AS total_poin,
                   COALESCE((
                       SELECT COUNT(DISTINCT c.challenge_id)
                       FROM SUBMISSION_CTF s
                       JOIN CHALLENGE_EVENT c ON s.challenge_id = c.challenge_id
                       WHERE s.username = u.username AND s.is_correct = TRUE
                   ), 0) AS jumlah_solve
            FROM PENGGUNA u
            {where_sql}
            ORDER BY {order_sql}
            """,
            tuple(params)
        )
        peringkat = cur.fetchall()

        return render_template(
            "tryout/leaderboard.html",
            peringkat=peringkat,
            q=q,
            urut=urut
        )

    except Exception as e:
        flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("dashboard"))
    finally:
        cur.close()
        conn.close()
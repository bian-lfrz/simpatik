from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import connectDB

pelatihan_bp = Blueprint("pelatihan", __name__, url_prefix="/pelatihan")

STATUS_PENDAFTARAN_ENUM = ["Menunggu", "Diterima", "Ditolak", "Dibatalkan"]

def cek_login():
    return "pengguna_id" in session


@pelatihan_bp.route("/jadwal", methods=["GET", "POST"])
def jadwal():
    if not cek_login():
        return redirect(url_for("auth.login"))

    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("dashboard"))

    try:
        if request.method == "POST":
            if session.get("role_id") != 1:
                flash("Hanya Admin yang dapat menambah jadwal!", "danger")
                return redirect(url_for("pelatihan.jadwal"))

            nama_pelatihan = request.form["nama_pelatihan"].strip()
            tanggal_waktu = request.form["tanggal_waktu"]
            lokasi = request.form["lokasi"].strip()
            deskripsi = request.form["deskripsi"].strip()

            cur.execute(
                """
                INSERT INTO PELATIHAN (nama_pelatihan, tanggal_waktu, lokasi, deskripsi)
                VALUES (%s, %s, %s, %s)
                """,
                (nama_pelatihan, tanggal_waktu, lokasi, deskripsi)
            )
            conn.commit()
            flash("Jadwal pelatihan berhasil ditambahkan!", "success")
            return redirect(url_for("pelatihan.jadwal"))

        q = request.args.get("q", "").strip()
        urut = request.args.get("urut", "terbaru")

        opsi_urut = {
            "terbaru": "tanggal_waktu DESC",
            "terlama": "tanggal_waktu ASC",
            "nama_asc": "nama_pelatihan ASC",
            "nama_desc": "nama_pelatihan DESC",
            "lokasi_asc": "lokasi ASC"
        }
        order_sql = opsi_urut.get(urut, "tanggal_waktu DESC")

        if q:
            cur.execute(
                f"""
                SELECT pelatihan_id, nama_pelatihan, tanggal_waktu, lokasi, deskripsi
                FROM PELATIHAN
                WHERE nama_pelatihan ILIKE %s OR lokasi ILIKE %s OR deskripsi ILIKE %s
                ORDER BY {order_sql}
                """,
                (f"%{q}%", f"%{q}%", f"%{q}%")
            )
        else:
            cur.execute(
                f"""
                SELECT pelatihan_id, nama_pelatihan, tanggal_waktu, lokasi, deskripsi
                FROM PELATIHAN
                ORDER BY {order_sql}
                """
            )
        daftar_jadwal = cur.fetchall()

        return render_template(
            "pelatihan/jadwal.html",
            daftar_jadwal=daftar_jadwal,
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


@pelatihan_bp.route("/jadwal/edit/<int:id>", methods=["GET", "POST"])
def edit_jadwal(id):
    if not cek_login() or session.get("role_id") != 1:
        flash("Akses ditolak!", "danger")
        return redirect(url_for("pelatihan.jadwal"))

    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("pelatihan.jadwal"))

    try:
        if request.method == "POST":
            nama_pelatihan = request.form["nama_pelatihan"].strip()
            tanggal_waktu = request.form["tanggal_waktu"]
            lokasi = request.form["lokasi"].strip()
            deskripsi = request.form["deskripsi"].strip()

            cur.execute(
                """
                UPDATE PELATIHAN
                SET nama_pelatihan = %s, tanggal_waktu = %s, lokasi = %s, deskripsi = %s
                WHERE pelatihan_id = %s
                """,
                (nama_pelatihan, tanggal_waktu, lokasi, deskripsi, id)
            )
            conn.commit()
            flash("Jadwal pelatihan berhasil diperbarui!", "success")
            return redirect(url_for("pelatihan.jadwal"))

        cur.execute(
            """
            SELECT pelatihan_id, nama_pelatihan, tanggal_waktu, lokasi, deskripsi
            FROM PELATIHAN
            WHERE pelatihan_id = %s
            """,
            (id,)
        )
        item = cur.fetchone()
        if not item:
            flash("Jadwal tidak ditemukan!", "warning")
            return redirect(url_for("pelatihan.jadwal"))

        return render_template("pelatihan/edit_jadwal.html", item=item)

    except Exception as e:
        conn.rollback()
        flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("pelatihan.jadwal"))
    finally:
        cur.close()
        conn.close()


@pelatihan_bp.route("/jadwal/hapus/<int:id>")
def hapus_jadwal(id):
    if not cek_login() or session.get("role_id") != 1:
        flash("Akses ditolak!", "danger")
        return redirect(url_for("pelatihan.jadwal"))

    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("pelatihan.jadwal"))

    try:
        # Hard Delete dengan ON DELETE CASCADE otomatis membersihkan pendaftaran, modul, tryout, & write-up terkait
        cur.execute("DELETE FROM PELATIHAN WHERE pelatihan_id = %s", (id,))
        conn.commit()
        flash("Jadwal pelatihan beserta seluruh data kelas terkait berhasil dihapus.", "info")
    except Exception as e:
        conn.rollback()
        flash(f"Gagal menghapus jadwal: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("pelatihan.jadwal"))


@pelatihan_bp.route("/daftar/<int:pelatihan_id>")
def daftar_pelatihan(pelatihan_id):
    if not cek_login() or session.get("role_id") != 3:
        flash("Hanya Anggota yang dapat mendaftar pelatihan!", "danger")
        return redirect(url_for("pelatihan.jadwal"))

    pengguna_id = session["pengguna_id"]
    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("pelatihan.jadwal"))

    try:
        cur.execute(
            """
            SELECT pendaftaran_id FROM PENDAFTARAN
            WHERE pengguna_id = %s AND pelatihan_id = %s
              AND status_pendaftaran IN ('Menunggu', 'Diterima')
            """,
            (pengguna_id, pelatihan_id)
        )
        if cur.fetchone():
            flash("Anda sudah terdaftar pada pelatihan ini!", "warning")
            return redirect(url_for("pelatihan.pendaftaran"))

        cur.execute(
            """
            INSERT INTO PENDAFTARAN (tanggal_daftar, status_pendaftaran, pengguna_id, pelatihan_id)
            VALUES (NOW(), 'Menunggu', %s, %s)
            """,
            (pengguna_id, pelatihan_id)
        )
        conn.commit()
        flash("Pendaftaran berhasil dikirim! Status: Menunggu konfirmasi Admin.", "success")
        return redirect(url_for("pelatihan.pendaftaran"))

    except Exception as e:
        conn.rollback()
        flash(f"Gagal mendaftar: {e}", "danger")
        return redirect(url_for("pelatihan.jadwal"))
    finally:
        cur.close()
        conn.close()


@pelatihan_bp.route("/pendaftaran")
def pendaftaran():
    if not cek_login():
        return redirect(url_for("auth.login"))

    role_id = session.get("role_id")
    pengguna_id = session.get("pengguna_id")

    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("dashboard"))

    try:
        pelatihan_id = request.args.get("pelatihan_id", type=int)
        q = request.args.get("q", "").strip()
        status_filter = request.args.get("status", "").strip()
        urut = request.args.get("urut", "terbaru")

        kelas_filter = None
        if pelatihan_id:
            cur.execute(
                "SELECT pelatihan_id, nama_pelatihan FROM PELATIHAN WHERE pelatihan_id = %s",
                (pelatihan_id,)
            )
            kelas_filter = cur.fetchone()

        opsi_urut = {
            "terbaru": "pd.tanggal_daftar DESC",
            "terlama": "pd.tanggal_daftar ASC",
            "pelatihan_asc": "pl.nama_pelatihan ASC",
            "status_asc": "pd.status_pendaftaran::TEXT ASC"
        }
        order_sql = opsi_urut.get(urut, "pd.tanggal_daftar DESC")

        if role_id == 3:
            conditions = ["pd.pengguna_id = %s"]
            params = [pengguna_id]

            if pelatihan_id:
                conditions.append("pd.pelatihan_id = %s")
                params.append(pelatihan_id)
            if q:
                conditions.append("(pl.nama_pelatihan ILIKE %s OR pl.lokasi ILIKE %s)")
                params.extend([f"%{q}%", f"%{q}%"])
            if status_filter and status_filter in STATUS_PENDAFTARAN_ENUM:
                conditions.append("pd.status_pendaftaran = %s")
                params.append(status_filter)

            where_sql = "WHERE " + " AND ".join(conditions)
            cur.execute(
                f"""
                SELECT pd.pendaftaran_id, pd.tanggal_daftar, pd.status_pendaftaran::TEXT,
                       pl.nama_pelatihan, pl.tanggal_waktu, pl.lokasi, pl.pelatihan_id
                FROM PENDAFTARAN pd
                JOIN PELATIHAN pl ON pd.pelatihan_id = pl.pelatihan_id
                {where_sql}
                ORDER BY {order_sql}
                """,
                tuple(params)
            )
        else:
            conditions = ["pg.is_delete = TRUE"]
            params = []

            if pelatihan_id:
                conditions.append("pd.pelatihan_id = %s")
                params.append(pelatihan_id)
            if q:
                conditions.append("(pl.nama_pelatihan ILIKE %s OR pg.nama_lengkap ILIKE %s OR pg.username ILIKE %s)")
                params.extend([f"%{q}%", f"%{q}%", f"%{q}%"])
            if status_filter and status_filter in STATUS_PENDAFTARAN_ENUM:
                conditions.append("pd.status_pendaftaran = %s")
                params.append(status_filter)

            where_sql = "WHERE " + " AND ".join(conditions)
            cur.execute(
                f"""
                SELECT pd.pendaftaran_id, pd.tanggal_daftar, pd.status_pendaftaran::TEXT,
                       pl.nama_pelatihan, pl.tanggal_waktu, pg.nama_lengkap, pg.username
                FROM PENDAFTARAN pd
                JOIN PELATIHAN pl ON pd.pelatihan_id = pl.pelatihan_id
                JOIN PENGGUNA pg ON pd.pengguna_id = pg.pengguna_id
                {where_sql}
                ORDER BY {order_sql}
                """,
                tuple(params)
            )
        data_pendaftaran = cur.fetchall()

        cur.execute("SELECT pelatihan_id, nama_pelatihan FROM PELATIHAN ORDER BY tanggal_waktu DESC")
        daftar_pelatihan = cur.fetchall()

        return render_template(
            "pelatihan/pendaftaran.html",
            data_pendaftaran=data_pendaftaran,
            daftar_pelatihan=daftar_pelatihan,
            pelatihan_id=pelatihan_id,
            kelas_filter=kelas_filter,
            q=q,
            status_filter=status_filter,
            urut=urut
        )

    except Exception as e:
        flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("dashboard"))
    finally:
        cur.close()
        conn.close()

@pelatihan_bp.route("/pendaftaran/status/<int:id>/<string:status_baru>")
def ubah_status_pendaftaran(id, status_baru):
    if not cek_login() or session.get("role_id") != 1:
        flash("Hanya Admin yang dapat memverifikasi pendaftaran!", "danger")
        return redirect(url_for("pelatihan.pendaftaran"))

    if status_baru not in ["Menunggu", "Diterima", "Ditolak"]:
        flash("Status verifikasi tidak valid!", "warning")
        return redirect(url_for("pelatihan.pendaftaran"))

    conn, cur = connectDB()
    try:
        cur.execute(
            """
            UPDATE PENDAFTARAN
            SET status_pendaftaran = %s
            WHERE pendaftaran_id = %s AND status_pendaftaran != 'Dibatalkan'
            """,
            (status_baru, id)
        )
        conn.commit()
        flash(f"Status pendaftaran diubah menjadi '{status_baru}'.", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Gagal mengubah status: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("pelatihan.pendaftaran"))


@pelatihan_bp.route("/pendaftaran/ubah-pilihan/<int:id>", methods=["POST"])
def ubah_pilihan_anggota(id):
    if not cek_login() or session.get("role_id") != 3:
        flash("Akses ditolak!", "danger")
        return redirect(url_for("pelatihan.pendaftaran"))

    pelatihan_baru_id = request.form["pelatihan_id"]
    pengguna_id = session["pengguna_id"]

    conn, cur = connectDB()
    try:
        cur.execute(
            """
            UPDATE PENDAFTARAN
            SET pelatihan_id = %s, tanggal_daftar = NOW()
            WHERE pendaftaran_id = %s AND pengguna_id = %s AND status_pendaftaran = 'Menunggu'
            """,
            (pelatihan_baru_id, id, pengguna_id)
        )
        conn.commit()
        flash("Pilihan pelatihan berhasil diperbarui!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Gagal mengubah pilihan: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("pelatihan.pendaftaran"))


@pelatihan_bp.route("/pendaftaran/batal/<int:id>")
def batal_pendaftaran(id):
    if not cek_login() or session.get("role_id") != 3:
        flash("Pembatalan hanya dapat dilakukan oleh Anggota yang bersangkutan!", "danger")
        return redirect(url_for("pelatihan.pendaftaran"))

    pengguna_id = session["pengguna_id"]

    conn, cur = connectDB()
    try:
        cur.execute(
            """
            UPDATE PENDAFTARAN
            SET status_pendaftaran = 'Dibatalkan'
            WHERE pendaftaran_id = %s AND pengguna_id = %s AND status_pendaftaran = 'Menunggu'
            """,
            (id, pengguna_id)
        )
        conn.commit()
        flash("Pendaftaran Anda telah dibatalkan.", "info")
    except Exception as e:
        conn.rollback()
        flash(f"Gagal membatalkan pendaftaran: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("pelatihan.pendaftaran"))
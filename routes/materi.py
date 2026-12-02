from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import connectDB

materi_bp = Blueprint("materi", __name__, url_prefix="/materi")


def cek_login():
    return "pengguna_id" in session


@materi_bp.route("/", methods=["GET", "POST"])
def index():
    if not cek_login() or session.get("role_id") not in [2, 3, 4]:
        flash("Halaman ini untuk Pemateri, Anggota, dan Pembimbing!", "danger")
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

        if request.method == "POST":
            if role_id != 2:
                flash("Hanya Pemateri yang dapat menambahkan materi!", "danger")
                return redirect(url_for("materi.index", pelatihan_id=pelatihan_id))

            judul = request.form["judul"].strip()
            link_file = request.form["link_file"].strip()
            deadline = request.form["deadline"]
            deskripsi = request.form["deskripsi"].strip()

            cur.execute(
                """
                INSERT INTO MODUL (judul, link_file, deadline, deskripsi, pelatihan_id)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (judul, link_file, deadline, deskripsi, pelatihan_id)
            )
            conn.commit()
            flash("Materi pembelajaran berhasil ditambahkan!", "success")
            return redirect(url_for("materi.index", pelatihan_id=pelatihan_id))

        # Tahap 1: Belum memilih kelas -> tampilkan daftar kelas
        if not pelatihan_id:
            if role_id == 3:
                cur.execute(
                    """
                    SELECT p.pelatihan_id, p.nama_pelatihan, p.tanggal_waktu, p.lokasi, p.deskripsi,
                           COUNT(DISTINCT m.modul_id) AS jml_modul,
                           COUNT(DISTINCT CASE WHEN pg.username = %s THEN pg.pengumpulan_id END) AS jml_jawaban
                    FROM PELATIHAN p
                    JOIN PENDAFTARAN pd ON p.pelatihan_id = pd.pelatihan_id
                    LEFT JOIN MODUL m ON p.pelatihan_id = m.pelatihan_id
                    LEFT JOIN PENGUMPULAN pg ON m.modul_id = pg.modul_id
                    WHERE pd.pengguna_id = %s AND pd.status_pendaftaran = 'Diterima'
                    GROUP BY p.pelatihan_id, p.nama_pelatihan, p.tanggal_waktu, p.lokasi, p.deskripsi
                    ORDER BY p.tanggal_waktu DESC
                    """,
                    (username, pengguna_id)
                )
            else:
                cur.execute(
                    """
                    SELECT p.pelatihan_id, p.nama_pelatihan, p.tanggal_waktu, p.lokasi, p.deskripsi,
                           COUNT(DISTINCT m.modul_id) AS jml_modul,
                           COUNT(DISTINCT CASE WHEN u_pg.is_delete = TRUE THEN pg.pengumpulan_id END) AS jml_jawaban
                    FROM PELATIHAN p
                    LEFT JOIN MODUL m ON p.pelatihan_id = m.pelatihan_id
                    LEFT JOIN PENGUMPULAN pg ON m.modul_id = pg.modul_id
                    LEFT JOIN PENGGUNA u_pg ON pg.username = u_pg.username
                    GROUP BY p.pelatihan_id, p.nama_pelatihan, p.tanggal_waktu, p.lokasi, p.deskripsi
                    ORDER BY p.tanggal_waktu DESC
                    """
                )
            daftar_kelas = cur.fetchall()

            return render_template(
                "materi/index.html",
                daftar_kelas=daftar_kelas,
                kelas_terpilih=None,
                daftar_materi=[],
                q="",
                urut="terbaru"
            )

        # Tahap 2: Kelas dipilih -> tampilkan modul di dalam kelas tersebut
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
            return redirect(url_for("materi.index"))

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
                return redirect(url_for("materi.index"))

        q = request.args.get("q", "").strip()
        urut = request.args.get("urut", "terbaru")

        opsi_urut = {
            "terbaru": "m.modul_id DESC",
            "deadline_asc": "m.deadline ASC",
            "deadline_desc": "m.deadline DESC",
            "judul_asc": "m.judul ASC",
            "judul_desc": "m.judul DESC"
        }
        order_sql = opsi_urut.get(urut, "m.modul_id DESC")

        if role_id == 3:
            jml_jawaban_sql = "COUNT(DISTINCT CASE WHEN pg.username = %s THEN pg.pengumpulan_id END) AS jml_jawaban"
            select_params = [username]
        else:
            jml_jawaban_sql = "COUNT(DISTINCT CASE WHEN u_pg.is_delete = TRUE THEN pg.pengumpulan_id END) AS jml_jawaban"
            select_params = []

        conditions = ["m.pelatihan_id = %s"]
        params = [pelatihan_id]
        if q:
            conditions.append("(m.judul ILIKE %s OR COALESCE(m.deskripsi, '') ILIKE %s)")
            params.extend([f"%{q}%", f"%{q}%"])

        where_sql = "WHERE " + " AND ".join(conditions)
        cur.execute(
            f"""
            SELECT m.modul_id, m.judul, m.link_file, m.deadline, m.deskripsi,
                   {jml_jawaban_sql}
            FROM MODUL m
            LEFT JOIN PENGUMPULAN pg ON m.modul_id = pg.modul_id
            LEFT JOIN PENGGUNA u_pg ON pg.username = u_pg.username
            {where_sql}
            GROUP BY m.modul_id, m.judul, m.link_file, m.deadline, m.deskripsi
            ORDER BY {order_sql}
            """,
            tuple(select_params + params)
        )
        daftar_materi = cur.fetchall()

        return render_template(
            "materi/index.html",
            daftar_kelas=[],
            kelas_terpilih=kelas_terpilih,
            daftar_materi=daftar_materi,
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


@materi_bp.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    if not cek_login() or session.get("role_id") != 2:
        flash("Akses ditolak!", "danger")
        return redirect(url_for("materi.index"))

    conn, cur = connectDB()
    try:
        if request.method == "POST":
            judul = request.form["judul"].strip()
            link_file = request.form["link_file"].strip()
            deadline = request.form["deadline"]
            deskripsi = request.form["deskripsi"].strip()
            pelatihan_id = request.form["pelatihan_id"]

            cur.execute(
                """
                UPDATE MODUL
                SET judul = %s, link_file = %s, deadline = %s, deskripsi = %s, pelatihan_id = %s
                WHERE modul_id = %s
                """,
                (judul, link_file, deadline, deskripsi, pelatihan_id, id)
            )
            conn.commit()
            flash("Materi berhasil diperbarui!", "success")
            return redirect(url_for("materi.index", pelatihan_id=pelatihan_id))

        cur.execute(
            "SELECT modul_id, judul, link_file, deadline, deskripsi, pelatihan_id FROM MODUL WHERE modul_id = %s",
            (id,)
        )
        materi = cur.fetchone()
        if not materi:
            flash("Materi tidak ditemukan!", "warning")
            return redirect(url_for("materi.index"))

        cur.execute("SELECT pelatihan_id, nama_pelatihan FROM PELATIHAN ORDER BY tanggal_waktu DESC")
        daftar_pelatihan = cur.fetchall()

        return render_template("materi/edit.html", materi=materi, daftar_pelatihan=daftar_pelatihan)

    except Exception as e:
        conn.rollback()
        flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("materi.index"))
    finally:
        cur.close()
        conn.close()


@materi_bp.route("/hapus/<int:id>")
def hapus(id):
    if not cek_login() or session.get("role_id") != 2:
        flash("Akses ditolak!", "danger")
        return redirect(url_for("materi.index"))

    pelatihan_id = request.args.get("pelatihan_id", type=int)
    conn, cur = connectDB()
    try:
        if not pelatihan_id:
            cur.execute("SELECT pelatihan_id FROM MODUL WHERE modul_id = %s", (id,))
            row = cur.fetchone()
            pelatihan_id = row[0] if row else None

        cur.execute("DELETE FROM MODUL WHERE modul_id = %s", (id,))
        conn.commit()
        flash("Materi beserta data pengumpulan terkait berhasil dihapus.", "info")
    except Exception as e:
        conn.rollback()
        flash(f"Gagal menghapus materi: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("materi.index", pelatihan_id=pelatihan_id) if pelatihan_id else url_for("materi.index"))


@materi_bp.route("/latihan/<int:modul_id>", methods=["GET", "POST"])
def latihan(modul_id):
    if not cek_login() or session.get("role_id") not in [2, 3, 4]:
        flash("Akses ditolak!", "danger")
        return redirect(url_for("dashboard"))

    role_id = session.get("role_id")
    pengguna_id = session.get("pengguna_id")
    username = session.get("username", "")

    conn, cur = connectDB()
    try:
        if request.method == "POST" and role_id == 3:
            cur.execute(
                """
                SELECT pd.pendaftaran_id
                FROM PENDAFTARAN pd
                JOIN MODUL m ON pd.pelatihan_id = m.pelatihan_id
                WHERE pd.pengguna_id = %s AND m.modul_id = %s AND pd.status_pendaftaran = 'Diterima'
                """,
                (pengguna_id, modul_id)
            )
            if not cur.fetchone():
                flash("Anda belum terdaftar atau belum diterima pada kelas pelatihan ini!", "danger")
                return redirect(url_for("materi.index"))

            link_jawaban = request.form["link_jawaban"].strip()
            catatan_anggota = request.form["catatan_anggota"].strip()

            cur.execute(
                """
                INSERT INTO PENGUMPULAN (link_jawaban, catatan_anggota, tanggal_submit, nilai, modul_id, username)
                VALUES (%s, %s, NOW(), 0, %s, %s)
                """,
                (link_jawaban, catatan_anggota, modul_id, username)
            )
            conn.commit()
            flash("Jawaban latihan berhasil dikumpulkan!", "success")
            return redirect(url_for("materi.latihan", modul_id=modul_id))

        cur.execute(
            """
            SELECT m.modul_id, m.judul, m.link_file, m.deadline, m.deskripsi, p.nama_pelatihan, p.pelatihan_id
            FROM MODUL m
            JOIN PELATIHAN p ON m.pelatihan_id = p.pelatihan_id
            WHERE m.modul_id = %s
            """,
            (modul_id,)
        )
        modul = cur.fetchone()
        if not modul:
            flash("Modul tidak ditemukan!", "warning")
            return redirect(url_for("materi.index"))

        q = request.args.get("q", "").strip()
        urut = request.args.get("urut", "terbaru")

        opsi_urut = {
            "terbaru": "pg.tanggal_submit DESC",
            "terlama": "pg.tanggal_submit ASC",
            "nilai_desc": "pg.nilai DESC",
            "nilai_asc": "pg.nilai ASC"
        }
        order_sql = opsi_urut.get(urut, "pg.tanggal_submit DESC")

        if role_id == 3:
            conditions = ["pg.modul_id = %s", "pg.username = %s"]
            params = [modul_id, username]
            if q:
                conditions.append("(pg.catatan_anggota ILIKE %s OR COALESCE(pg.catatan_penilai, '') ILIKE %s)")
                params.extend([f"%{q}%", f"%{q}%"])

            where_sql = "WHERE " + " AND ".join(conditions)
            cur.execute(
                f"""
                SELECT pg.pengumpulan_id, pg.link_jawaban, pg.catatan_anggota, pg.tanggal_submit,
                       pg.nilai, pg.catatan_penilai, u.nama_lengkap
                FROM PENGUMPULAN pg
                JOIN PENGGUNA u ON pg.username = u.username
                {where_sql}
                ORDER BY {order_sql}
                """,
                tuple(params)
            )
        else:
            conditions = ["pg.modul_id = %s", "u.is_delete = TRUE"]
            params = [modul_id]
            if q:
                conditions.append(
                    "(pg.catatan_anggota ILIKE %s OR u.nama_lengkap ILIKE %s OR u.username ILIKE %s)"
                )
                params.extend([f"%{q}%", f"%{q}%", f"%{q}%"])

            where_sql = "WHERE " + " AND ".join(conditions)
            cur.execute(
                f"""
                SELECT pg.pengumpulan_id, pg.link_jawaban, pg.catatan_anggota, pg.tanggal_submit,
                       pg.nilai, pg.catatan_penilai, u.nama_lengkap
                FROM PENGUMPULAN pg
                JOIN PENGGUNA u ON pg.username = u.username
                {where_sql}
                ORDER BY {order_sql}
                """,
                tuple(params)
            )
        daftar_pengumpulan = cur.fetchall()

        return render_template(
            "materi/latihan.html",
            modul=modul,
            daftar_pengumpulan=daftar_pengumpulan,
            q=q,
            urut=urut
        )

    except Exception as e:
        conn.rollback()
        flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("materi.index"))
    finally:
        cur.close()
        conn.close()


@materi_bp.route("/latihan/nilai/<int:pengumpulan_id>", methods=["POST"])
def nilai_latihan(pengumpulan_id):
    if not cek_login() or session.get("role_id") not in [2, 4]:
        flash("Akses ditolak!", "danger")
        return redirect(url_for("materi.index"))

    nilai = request.form["nilai"]
    catatan_penilai = request.form["catatan_penilai"].strip()
    modul_id = request.form["modul_id"]

    conn, cur = connectDB()
    try:
        cur.execute(
            """
            UPDATE PENGUMPULAN
            SET nilai = %s, catatan_penilai = %s
            WHERE pengumpulan_id = %s
            """,
            (nilai, catatan_penilai, pengumpulan_id)
        )
        conn.commit()
        flash("Nilai latihan berhasil disimpan!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Gagal menyimpan nilai: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("materi.latihan", modul_id=modul_id))
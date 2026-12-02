from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import connectDB

kas_bp = Blueprint("kas", __name__, url_prefix="/kas")

STATUS_TRANSAKSI_ENUM = ["Lunas", "Belum Lunas", "Dibatalkan"]
JENIS_TRANSAKSI_ENUM = ["Pemasukan", "Pengeluaran"]

def cek_login():
    return "pengguna_id" in session


@kas_bp.route("/", methods=["GET", "POST"])
def index():
    if not cek_login():
        return redirect(url_for("auth.login"))

    role_id = session.get("role_id")
    pengguna_id = session.get("pengguna_id")

    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("dashboard"))

    try:
        if request.method == "POST":
            if role_id != 1:
                flash("Hanya Admin yang dapat mencatat transaksi kas!", "danger")
                return redirect(url_for("kas.index"))

            jenis_transaksi = request.form["jenis_transaksi"].strip()
            nominal = request.form["nominal"]
            periode_raw = request.form["periode"].strip()
            status_transaksi = request.form["status_transaksi"].strip()
            anggota_id = request.form.get("pengguna_id", "").strip() or None
            keterangan = request.form.get("keterangan", "").strip()

            if jenis_transaksi not in JENIS_TRANSAKSI_ENUM or status_transaksi not in STATUS_TRANSAKSI_ENUM:
                flash("Jenis atau status transaksi tidak valid!", "warning")
                return redirect(url_for("kas.index"))

            # Konversi input YYYY-MM menjadi DATE YYYY-MM-01
            periode_date = f"{periode_raw}-01" if len(periode_raw) == 7 else periode_raw

            cur.execute(
                """
                INSERT INTO UANG_KAS
                    (nominal, periode, tanggal_bayar, status_transaksi, pengguna_id, jenis_transaksi, keterangan)
                VALUES (%s, %s, NOW(), %s, %s, %s, %s)
                """,
                (nominal, periode_date, status_transaksi, anggota_id, jenis_transaksi, keterangan)
            )
            conn.commit()
            flash("Transaksi kas berhasil dicatat!", "success")
            return redirect(url_for("kas.index"))

        # Ringkasan saldo global (tetap menghitung transaksi Lunas dari akun nonaktif/soft delete)
        cur.execute(
            """
            SELECT
                COALESCE(SUM(CASE WHEN jenis_transaksi = 'Pemasukan' AND status_transaksi = 'Lunas' THEN nominal ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN jenis_transaksi = 'Pengeluaran' AND status_transaksi = 'Lunas' THEN nominal ELSE 0 END), 0)
            FROM UANG_KAS
            """
        )
        ringkasan = cur.fetchone()
        total_pemasukan = ringkasan[0]
        total_pengeluaran = ringkasan[1]
        saldo_kas = total_pemasukan - total_pengeluaran

        q = request.args.get("q", "").strip()
        jenis_filter = request.args.get("jenis", "").strip()
        status_filter = request.args.get("status", "").strip()
        urut = request.args.get("urut", "terbaru")

        opsi_urut = {
            "terbaru": "uk.tanggal_bayar DESC, uk.kas_id DESC",
            "terlama": "uk.tanggal_bayar ASC, uk.kas_id ASC",
            "periode_desc": "uk.periode DESC, uk.kas_id DESC",
            "nominal_desc": "uk.nominal DESC",
            "nominal_asc": "uk.nominal ASC"
        }
        order_sql = opsi_urut.get(urut, "uk.tanggal_bayar DESC, uk.kas_id DESC")

        conditions = []
        params = []

        if role_id == 3:
            conditions.append("uk.pengguna_id = %s")
            params.append(pengguna_id)

        if q:
            conditions.append("(COALESCE(pg.nama_lengkap, '') ILIKE %s OR COALESCE(uk.keterangan, '') ILIKE %s)")
            params.extend([f"%{q}%", f"%{q}%"])
        if jenis_filter and jenis_filter in JENIS_TRANSAKSI_ENUM:
            conditions.append("uk.jenis_transaksi = %s")
            params.append(jenis_filter)
        if status_filter and status_filter in STATUS_TRANSAKSI_ENUM:
            conditions.append("uk.status_transaksi = %s")
            params.append(status_filter)

        where_sql = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        cur.execute(
            f"""
            SELECT uk.kas_id,
                   uk.nominal,
                   uk.periode,
                   uk.tanggal_bayar,
                   uk.status_transaksi::TEXT,
                   uk.jenis_transaksi::TEXT,
                   uk.keterangan,
                   CASE
                       WHEN pg.pengguna_id IS NULL THEN 'Umum / Operasional'
                       WHEN pg.is_delete = FALSE THEN pg.nama_lengkap || ' (Nonaktif)'
                       ELSE pg.nama_lengkap
                   END AS nama_anggota,
                   COALESCE(pg.username, '-') AS username
            FROM UANG_KAS uk
            LEFT JOIN PENGGUNA pg ON uk.pengguna_id = pg.pengguna_id
            {where_sql}
            ORDER BY {order_sql}
            """,
            tuple(params)
        )
        data_kas = cur.fetchall()

        # Dropdown anggota aktif saja (is_delete = TRUE) untuk input transaksi baru
        cur.execute(
            """
            SELECT pengguna_id, nama_lengkap, username
            FROM PENGGUNA
            WHERE role_id = 3 AND is_delete = TRUE
            ORDER BY nama_lengkap ASC
            """
        )
        daftar_anggota = cur.fetchall()

        return render_template(
            "kas/index.html",
            riwayat_kas=data_kas,
            daftar_anggota=daftar_anggota,
            total_pemasukan=total_pemasukan,
            total_pengeluaran=total_pengeluaran,
            saldo_kas=saldo_kas,
            q=q,
            jenis_filter=jenis_filter,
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


@kas_bp.route("/status/<int:id>/<string:status_baru>")
def ubah_status(id, status_baru):
    if not cek_login() or session.get("role_id") != 1:
        flash("Hanya Admin yang dapat mengubah status transaksi kas!", "danger")
        return redirect(url_for("kas.index"))

    if status_baru not in STATUS_TRANSAKSI_ENUM:
        flash("Status transaksi tidak valid!", "warning")
        return redirect(url_for("kas.index"))

    conn, cur = connectDB()
    try:
        if status_baru == "Lunas":
            cur.execute(
                """
                UPDATE UANG_KAS
                SET status_transaksi = %s, tanggal_bayar = NOW()
                WHERE kas_id = %s
                """,
                (status_baru, id)
            )
        else:
            cur.execute(
                """
                UPDATE UANG_KAS
                SET status_transaksi = %s
                WHERE kas_id = %s
                """,
                (status_baru, id)
            )
        conn.commit()
        flash(f"Status transaksi kas diubah menjadi '{status_baru}'.", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Gagal mengubah status transaksi: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("kas.index"))
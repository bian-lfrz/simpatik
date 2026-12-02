from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import connectDB

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

def cek_admin():
    return "pengguna_id" in session and session.get("role_id") == 1


@admin_bp.route("/pengguna", methods=["GET", "POST"])
def kelola_pengguna():
    if not cek_admin():
        flash("Akses ditolak! Halaman ini khusus Admin.", "danger")
        return redirect(url_for("dashboard"))

    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("dashboard"))

    try:
        if request.method == "POST":
            username = request.form["username"].strip()
            password = request.form["password"].strip()
            nama_lengkap = request.form["nama_lengkap"].strip()
            email = request.form["email"].strip()
            role_id = request.form["role_id"]

            cur.execute("SELECT pengguna_id FROM PENGGUNA WHERE username = %s", (username,))
            if cur.fetchone():
                flash("Username sudah digunakan!", "warning")
                return redirect(url_for("admin.kelola_pengguna"))

            cur.execute(
                """
                INSERT INTO PENGGUNA (username, passwords, nama_lengkap, email, role_id, is_delete)
                VALUES (%s, %s, %s, %s, %s, TRUE)
                """,
                (username, password, nama_lengkap, email, role_id)
            )
            conn.commit()
            flash("Pengguna baru berhasil ditambahkan!", "success")
            return redirect(url_for("admin.kelola_pengguna"))

        q = request.args.get("q", "").strip()
        role_filter = request.args.get("role", "").strip()
        urut = request.args.get("urut", "id_asc")

        opsi_urut = {
            "id_asc": "p.pengguna_id ASC",
            "id_desc": "p.pengguna_id DESC",
            "nama_asc": "p.nama_lengkap ASC",
            "nama_desc": "p.nama_lengkap DESC",
            "username_asc": "p.username ASC"
        }
        order_sql = opsi_urut.get(urut, "p.pengguna_id ASC")

        conditions = ["p.is_delete = TRUE"]
        params = []

        if q:
            conditions.append("(p.nama_lengkap ILIKE %s OR p.username ILIKE %s OR p.email ILIKE %s)")
            params.extend([f"%{q}%", f"%{q}%", f"%{q}%"])
        if role_filter:
            conditions.append("p.role_id = %s")
            params.append(role_filter)

        where_sql = "WHERE " + " AND ".join(conditions)
        cur.execute(
            f"""
            SELECT p.pengguna_id, p.username, p.nama_lengkap, p.email, r.nama_role
            FROM PENGGUNA p
            JOIN ROLES r ON p.role_id = r.role_id
            {where_sql}
            ORDER BY {order_sql}
            """,
            tuple(params)
        )
        daftar_pengguna = cur.fetchall()

        cur.execute("SELECT role_id, nama_role FROM ROLES ORDER BY role_id ASC")
        daftar_role = cur.fetchall()

        return render_template(
            "admin/pengguna.html",
            daftar_pengguna=daftar_pengguna,
            daftar_role=daftar_role,
            q=q,
            role_filter=role_filter,
            urut=urut
        )

    except Exception as e:
        conn.rollback()
        flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("dashboard"))
    finally:
        cur.close()
        conn.close()


@admin_bp.route("/pengguna/edit/<int:id>", methods=["GET", "POST"])
def edit_pengguna(id):
    if not cek_admin():
        flash("Akses ditolak! Halaman ini khusus Admin.", "danger")
        return redirect(url_for("dashboard"))

    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("admin.kelola_pengguna"))

    try:
        if request.method == "POST":
            nama_lengkap = request.form["nama_lengkap"].strip()
            email = request.form["email"].strip()
            role_id = request.form["role_id"]
            password_baru = request.form["password"].strip()

            if password_baru:
                cur.execute(
                    """
                    UPDATE PENGGUNA
                    SET nama_lengkap = %s, email = %s, role_id = %s, passwords = %s
                    WHERE pengguna_id = %s AND is_delete = TRUE
                    """,
                    (nama_lengkap, email, role_id, password_baru, id)
                )
            else:
                cur.execute(
                    """
                    UPDATE PENGGUNA
                    SET nama_lengkap = %s, email = %s, role_id = %s
                    WHERE pengguna_id = %s AND is_delete = TRUE
                    """,
                    (nama_lengkap, email, role_id, id)
                )

            conn.commit()
            flash("Data dan role pengguna berhasil diperbarui!", "success")
            return redirect(url_for("admin.kelola_pengguna"))

        cur.execute(
            """
            SELECT pengguna_id, username, nama_lengkap, email, role_id
            FROM PENGGUNA
            WHERE pengguna_id = %s AND is_delete = TRUE
            """,
            (id,)
        )
        user = cur.fetchone()

        if not user:
            flash("Pengguna tidak ditemukan!", "warning")
            return redirect(url_for("admin.kelola_pengguna"))

        cur.execute("SELECT role_id, nama_role FROM ROLES ORDER BY role_id ASC")
        daftar_role = cur.fetchall()

        return render_template("admin/edit_pengguna.html", user=user, daftar_role=daftar_role)

    except Exception as e:
        conn.rollback()
        flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("admin.kelola_pengguna"))
    finally:
        cur.close()
        conn.close()


@admin_bp.route("/pengguna/hapus/<int:id>")
def hapus_pengguna(id):
    if not cek_admin():
        flash("Akses ditolak!", "danger")
        return redirect(url_for("dashboard"))

    if id == session.get("pengguna_id"):
        flash("Anda tidak dapat menghapus akun Anda sendiri yang sedang login!", "warning")
        return redirect(url_for("admin.kelola_pengguna"))

    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("admin.kelola_pengguna"))

    try:
        # Soft Delete: ubah is_delete menjadi FALSE (data tetap ada di DB, tidak ditampilkan)
        cur.execute("UPDATE PENGGUNA SET is_delete = FALSE WHERE pengguna_id = %s", (id,))
        conn.commit()
        flash("Pengguna berhasil dihapus (soft delete).", "info")
    except Exception as e:
        conn.rollback()
        flash(f"Gagal menghapus pengguna: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("admin.kelola_pengguna"))
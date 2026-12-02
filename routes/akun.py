from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import connectDB

akun_bp = Blueprint("akun", __name__, url_prefix="/akun")


@akun_bp.route("/profil", methods=["GET", "POST"])
def profil():
    if "pengguna_id" not in session:
        return redirect(url_for("auth.login"))

    pengguna_id = session["pengguna_id"]
    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("dashboard"))

    try:
        if request.method == "POST":
            nama_lengkap = request.form["nama_lengkap"].strip()
            email = request.form["email"].strip()
            password_lama = request.form.get("password_lama", "").strip()
            password_baru = (
                request.form.get("password_baru", "").strip()
                or request.form.get("password", "").strip()
            )

            cur.execute(
                "SELECT pengguna_id FROM PENGGUNA WHERE email = %s AND pengguna_id != %s",
                (email, pengguna_id)
            )
            if cur.fetchone():
                flash("Email sudah digunakan oleh akun lain!", "warning")
                return redirect(url_for("akun.profil"))

            if password_baru:
                cur.execute(
                    "SELECT passwords FROM PENGGUNA WHERE pengguna_id = %s AND is_delete = TRUE",
                    (pengguna_id,)
                )
                row = cur.fetchone()
                if not row or (password_lama and row[0] != password_lama):
                    flash("Password lama tidak sesuai!", "danger")
                    return redirect(url_for("akun.profil"))

                cur.execute(
                    """
                    UPDATE PENGGUNA
                    SET nama_lengkap = %s, email = %s, passwords = %s
                    WHERE pengguna_id = %s AND is_delete = TRUE
                    """,
                    (nama_lengkap, email, password_baru, pengguna_id)
                )
            else:
                cur.execute(
                    """
                    UPDATE PENGGUNA
                    SET nama_lengkap = %s, email = %s
                    WHERE pengguna_id = %s AND is_delete = TRUE
                    """,
                    (nama_lengkap, email, pengguna_id)
                )

            conn.commit()
            session["nama_lengkap"] = nama_lengkap
            flash("Profil akun berhasil diperbarui!", "success")
            return redirect(url_for("akun.profil"))

        cur.execute(
            """
            SELECT p.pengguna_id, p.username, p.nama_lengkap, p.email, r.nama_role
            FROM PENGGUNA p
            JOIN ROLES r ON p.role_id = r.role_id
            WHERE p.pengguna_id = %s AND p.is_delete = TRUE
            """,
            (pengguna_id,)
        )
        data_profil = cur.fetchone()

        if not data_profil:
            session.clear()
            flash("Akun tidak ditemukan atau sudah dinonaktifkan.", "danger")
            return redirect(url_for("auth.login"))

        return render_template("akun/profil.html", profil=data_profil, user=data_profil)

    except Exception as e:
        conn.rollback()
        flash(f"Terjadi kesalahan: {e}", "danger")
        return redirect(url_for("dashboard"))
    finally:
        cur.close()
        conn.close()


@akun_bp.route("/nonaktifkan", methods=["POST"])
def nonaktifkan_akun():
    if "pengguna_id" not in session:
        return redirect(url_for("auth.login"))

    pengguna_id = session["pengguna_id"]
    conn, cur = connectDB()
    if not conn:
        flash("Koneksi database gagal!", "danger")
        return redirect(url_for("akun.profil"))

    try:
        # Soft Delete: ubah is_delete menjadi FALSE (data tetap ada di DB, tidak ditampilkan)
        cur.execute(
            "UPDATE PENGGUNA SET is_delete = FALSE WHERE pengguna_id = %s",
            (pengguna_id,)
        )
        conn.commit()
        session.clear()
        flash("Akun Anda telah dinonaktifkan.", "info")
        return redirect(url_for("auth.login"))
    except Exception as e:
        conn.rollback()
        flash(f"Gagal menonaktifkan akun: {e}", "danger")
        return redirect(url_for("akun.profil"))
    finally:
        cur.close()
        conn.close()
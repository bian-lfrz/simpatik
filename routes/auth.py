from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import connectDB

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()
        nama_lengkap = request.form["nama_lengkap"].strip()
        email = request.form["email"].strip()
        role_id = 3

        conn, cur = connectDB()
        if not conn:
            flash("Koneksi database gagal!", "danger")
            return redirect(url_for("auth.register"))

        try:
            cur.execute("SELECT pengguna_id FROM PENGGUNA WHERE username = %s", (username,))
            if cur.fetchone():
                flash("Username sudah digunakan, coba yang lain!", "warning")
                return redirect(url_for("auth.register"))

            cur.execute(
                """
                INSERT INTO PENGGUNA (username, passwords, nama_lengkap, email, role_id, is_delete)
                VALUES (%s, %s, %s, %s, %s, TRUE)
                """,
                (username, password, nama_lengkap, email, role_id)
            )
            conn.commit()
            flash("Registrasi berhasil sebagai Anggota! Silakan login.", "success")
            return redirect(url_for("auth.login"))

        except Exception as e:
            conn.rollback()
            flash(f"Gagal mendaftar: {e}", "danger")
            return redirect(url_for("auth.register"))
        finally:
            cur.close()
            conn.close()

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        conn, cur = connectDB()
        if not conn:
            flash("Koneksi database gagal!", "danger")
            return redirect(url_for("auth.login"))

        try:
            cur.execute(
                """
                SELECT p.pengguna_id, p.username, p.nama_lengkap, p.role_id, r.nama_role
                FROM PENGGUNA p
                JOIN ROLES r ON p.role_id = r.role_id
                WHERE p.username = %s AND p.passwords = %s AND p.is_delete = TRUE
                """,
                (username, password)
            )
            user = cur.fetchone()

            if not user:
                flash("Username/Password salah !!", "danger")
                return redirect(url_for("auth.login"))

            session["pengguna_id"] = user[0]
            session["username"] = user[1]
            session["nama_lengkap"] = user[2]
            session["role_id"] = user[3]
            session["nama_role"] = user[4]

            return redirect(url_for("dashboard"))

        except Exception as e:
            flash(f"Terjadi kesalahan: {e}", "danger")
            return redirect(url_for("auth.login"))
        finally:
            cur.close()
            conn.close()

    return render_template("auth/login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Berhasil logout.", "info")
    return redirect(url_for("auth.login"))
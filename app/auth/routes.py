from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from ..extensions import db
from ..models import User, Role
from ..utils.logging import log_activity

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        if current_user.role and current_user.role.name == "admin":
            return redirect(url_for("admin.dashboard"))
        if current_user.role and current_user.role.name == "petugas":
            return redirect(url_for("petugas.dashboard"))
        return redirect(url_for("public.home"))
    
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session.clear()
            
            login_user(user, remember=True)
            
            session.permanent = True
            session.modified = True
            
            log_activity("login", user_id=user.id)
            flash("Berhasil masuk", "success")
            
            if user.role and user.role.name == "admin":
                return redirect(url_for("admin.dashboard"))
            if user.role and user.role.name == "petugas":
                return redirect(url_for("petugas.dashboard"))
            return redirect(url_for("public.home"))
        flash("Username atau kata sandi salah", "danger")
    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    flash("Registrasi hanya untuk admin/petugas. Hubungi administrator untuk akses.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/logout")
@login_required
def logout():
    log_activity("logout", user_id=current_user.id)
    
    logout_user()
    
    session.clear()
    
    flash("Berhasil keluar", "info")
    
    response = redirect(url_for("auth.login"))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, private, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    
    return response

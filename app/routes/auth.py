from flask import Blueprint, request, jsonify, redirect
from flask_login import login_user, logout_user, login_required, current_user
from ..models import User

bp = Blueprint("auth", __name__)

@bp.route("/api/login", methods=["POST"])
def login():
    d = request.get_json() or {}
    u = User.query.filter_by(username=d.get("username", "")).first()
    if u and u.check_password(d.get("password", "")):
        login_user(u)
        return jsonify(ok=True, name=u.name, role=u.role)
    return jsonify(ok=False, error="Invalid username or password"), 401

@bp.route("/api/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return jsonify(ok=True)

@bp.route("/api/me")
@login_required
def me():
    return jsonify(name=current_user.name, role=current_user.role)

@bp.route("/logout")
def logout_page():
    logout_user()
    return redirect("/login")

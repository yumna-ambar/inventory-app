import json, os
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from ..models import db, User

bp = Blueprint("settings", __name__, url_prefix="/api")
FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "settings.json")
DEFAULTS = {"shop_name": "My Shop", "tax_pct": 18, "currency": "₹", "low_stock_threshold": 10}

def load():
    d = dict(DEFAULTS)
    try:
        d.update(json.load(open(FILE)))
    except Exception:
        pass
    return d

@bp.route("/settings", methods=["GET"])
@login_required
def get_settings():
    return jsonify(load())

@bp.route("/settings", methods=["POST"])
@login_required
def update_settings():
    inc = request.get_json() or {}
    d = load()
    for k in DEFAULTS:
        if k in inc:
            d[k] = inc[k]
    json.dump(d, open(FILE, "w"), indent=2)
    return jsonify(ok=True)

@bp.route("/users", methods=["GET"])
@login_required
def list_users():
    if current_user.role != "owner":
        return jsonify(error="Forbidden"), 403
    return jsonify([dict(id=u.id, name=u.name, username=u.username, role=u.role) for u in User.query.all()])

@bp.route("/users", methods=["POST"])
@login_required
def add_user():
    if current_user.role != "owner":
        return jsonify(error="Forbidden"), 403
    d = request.get_json() or {}
    name = (d.get("name") or "").strip()
    username = (d.get("username") or "").strip()
    password = d.get("password") or ""
    role = d.get("role", "staff")
    if not name or not username or not password:
        return jsonify(error="Name, username, password required"), 400
    if User.query.filter_by(username=username).first():
        return jsonify(error="Username exists"), 400
    u = User(name=name, username=username, role=role)
    u.set_password(password)
    db.session.add(u); db.session.commit()
    return jsonify(dict(id=u.id, name=u.name, username=u.username, role=u.role)), 201

@bp.route("/users/<int:uid>", methods=["DELETE"])
@login_required
def delete_user(uid):
    if current_user.role != "owner":
        return jsonify(error="Forbidden"), 403
    if uid == current_user.id:
        return jsonify(error="Cannot delete yourself"), 400
    u = db.get_or_404(User, uid)
    db.session.delete(u); db.session.commit()
    return jsonify(ok=True)
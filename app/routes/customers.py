from flask import Blueprint, request, jsonify
from flask_login import login_required
from ..models import db, Customer, Supplier

bp = Blueprint("customers", __name__, url_prefix="/api")

def cjson(c):
    return dict(id=c.id, name=c.name, phone=c.phone, email=c.email)

def sjson(s):
    return dict(id=s.id, name=s.name, phone=s.phone, email=s.email)

# ---- Customers ----
@bp.route("/customers", methods=["GET"])
@login_required
def list_customers():
    q = Customer.query
    s = request.args.get("search", "").strip()
    if s:
        q = q.filter(Customer.name.ilike(f"%{s}%") | Customer.phone.ilike(f"%{s}%"))
    return jsonify([cjson(c) for c in q.order_by(Customer.name)])

@bp.route("/customers", methods=["POST"])
@login_required
def add_customer():
    d = request.get_json() or {}
    name = (d.get("name") or "").strip()
    if not name:
        return jsonify(error="Name required"), 400
    c = Customer(name=name, phone=d.get("phone"), email=d.get("email"))
    db.session.add(c); db.session.commit()
    return jsonify(cjson(c)), 201

@bp.route("/customers/<int:cid>", methods=["PUT"])
@login_required
def edit_customer(cid):
    c = db.get_or_404(Customer, cid)
    d = request.get_json() or {}
    for f in ("name", "phone", "email"):
        if f in d: setattr(c, f, d[f])
    db.session.commit()
    return jsonify(cjson(c))

@bp.route("/customers/<int:cid>", methods=["DELETE"])
@login_required
def delete_customer(cid):
    c = db.get_or_404(Customer, cid)
    db.session.delete(c); db.session.commit()
    return jsonify(ok=True)

# ---- Suppliers ----
@bp.route("/suppliers", methods=["GET"])
@login_required
def list_suppliers():
    q = Supplier.query
    s = request.args.get("search", "").strip()
    if s:
        q = q.filter(Supplier.name.ilike(f"%{s}%"))
    return jsonify([sjson(s) for s in q.order_by(Supplier.name)])

@bp.route("/suppliers", methods=["POST"])
@login_required
def add_supplier():
    d = request.get_json() or {}
    name = (d.get("name") or "").strip()
    if not name:
        return jsonify(error="Name required"), 400
    s = Supplier(name=name, phone=d.get("phone"), email=d.get("email"))
    db.session.add(s); db.session.commit()
    return jsonify(sjson(s)), 201

@bp.route("/suppliers/<int:sid>", methods=["PUT"])
@login_required
def edit_supplier(sid):
    s = db.get_or_404(Supplier, sid)
    d = request.get_json() or {}
    for f in ("name", "phone", "email"):
        if f in d: setattr(s, f, d[f])
    db.session.commit()
    return jsonify(sjson(s))

@bp.route("/suppliers/<int:sid>", methods=["DELETE"])
@login_required
def delete_supplier(sid):
    s = db.get_or_404(Supplier, sid)
    db.session.delete(s); db.session.commit()
    return jsonify(ok=True)
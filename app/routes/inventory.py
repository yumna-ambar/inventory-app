from flask import Blueprint, request, jsonify
from flask_login import login_required
from ..models import db, Product, Category, StockMovement

bp = Blueprint("inventory", __name__, url_prefix="/api")

def pjson(p):
    return dict(id=p.id, sku=p.sku, name=p.name,
                category_id=p.category_id,
                category=p.category.name if p.category else None,
                supplier_id=p.supplier_id,
                cost_price=p.cost_price, price=p.price, stock=p.stock,
                reorder_level=p.reorder_level, unit=p.unit, is_low=p.is_low)

# ---- Categories ----
@bp.route("/categories", methods=["GET"])
@login_required
def list_categories():
    return jsonify([dict(id=c.id, name=c.name) for c in Category.query.order_by(Category.name)])

@bp.route("/categories", methods=["POST"])
@login_required
def add_category():
    name = (request.get_json() or {}).get("name", "").strip()
    if not name:
        return jsonify(error="Name required"), 400
    if Category.query.filter_by(name=name).first():
        return jsonify(error="Category exists"), 400
    c = Category(name=name)
    db.session.add(c); db.session.commit()
    return jsonify(id=c.id, name=c.name), 201

# ---- Products ----
@bp.route("/products", methods=["GET"])
@login_required
def list_products():
    q = Product.query
    s = request.args.get("search", "").strip()
    cat = request.args.get("category_id", type=int)
    if s:
        q = q.filter(Product.name.ilike(f"%{s}%") | Product.sku.ilike(f"%{s}%"))
    if cat:
        q = q.filter_by(category_id=cat)
    return jsonify([pjson(p) for p in q.order_by(Product.name)])

@bp.route("/products/<int:pid>", methods=["GET"])
@login_required
def get_product(pid):
    return jsonify(pjson(db.get_or_404(Product, pid)))

@bp.route("/products", methods=["POST"])
@login_required
def add_product():
    d = request.get_json() or {}
    if not d.get("sku") or not d.get("name") or d.get("price") is None:
        return jsonify(error="sku, name, price required"), 400
    if Product.query.filter_by(sku=d["sku"]).first():
        return jsonify(error="SKU already exists"), 400
    p = Product(sku=d["sku"], name=d["name"], category_id=d.get("category_id"),
                supplier_id=d.get("supplier_id"),
                cost_price=float(d.get("cost_price", 0)), price=float(d["price"]),
                stock=int(d.get("stock", 0)), reorder_level=int(d.get("reorder_level", 10)),
                unit=d.get("unit", "pcs"))
    db.session.add(p); db.session.flush()
    if p.stock:
        db.session.add(StockMovement(product_id=p.id, change=p.stock, reason="opening"))
    db.session.commit()
    return jsonify(pjson(p)), 201

@bp.route("/products/<int:pid>", methods=["PUT"])
@login_required
def edit_product(pid):
    p = db.get_or_404(Product, pid)
    d = request.get_json() or {}
    for f in ("name", "category_id", "supplier_id", "unit"):
        if f in d: setattr(p, f, d[f])
    for f in ("cost_price", "price"):
        if f in d: setattr(p, f, float(d[f]))
    if "reorder_level" in d: p.reorder_level = int(d["reorder_level"])
    db.session.commit()
    return jsonify(pjson(p))

@bp.route("/products/<int:pid>", methods=["DELETE"])
@login_required
def delete_product(pid):
    p = db.get_or_404(Product, pid)
    StockMovement.query.filter_by(product_id=pid).delete()
    db.session.delete(p); db.session.commit()
    return jsonify(ok=True)

# ---- Stock adjust + history + low stock ----
@bp.route("/products/<int:pid>/adjust", methods=["POST"])
@login_required
def adjust_stock(pid):
    p = db.get_or_404(Product, pid)
    d = request.get_json() or {}
    change = int(d.get("change", 0))
    if change == 0:
        return jsonify(error="Change cannot be 0"), 400
    if p.stock + change < 0:
        return jsonify(error="Stock cannot go below 0"), 400
    p.stock += change
    db.session.add(StockMovement(product_id=p.id, change=change,
                                 reason=d.get("reason", "adjustment")))
    db.session.commit()
    return jsonify(pjson(p))

@bp.route("/products/<int:pid>/history")
@login_required
def history(pid):
    rows = StockMovement.query.filter_by(product_id=pid)\
        .order_by(StockMovement.created_at.desc()).limit(50)
    return jsonify([dict(change=m.change, reason=m.reason,
                         at=m.created_at.strftime("%Y-%m-%d %H:%M")) for m in rows])

@bp.route("/low-stock")
@login_required
def low_stock():
    items = Product.query.filter(Product.stock <= Product.reorder_level)\
        .order_by(Product.stock).all()
    return jsonify(count=len(items), items=[pjson(p) for p in items])
from flask import Blueprint, request, jsonify
from flask_login import login_required
from ..models import db, Product, Supplier, StockMovement

bp = Blueprint("purchases", __name__, url_prefix="/api")

@bp.route("/purchases", methods=["GET"])
@login_required
def list_purchases():
    rows = StockMovement.query.filter(StockMovement.reason.in_(["restock", "opening"]))\
        .order_by(StockMovement.created_at.desc()).limit(100).all()
    return jsonify([dict(
        id=m.id, product=m.product.name, sku=m.product.sku,
        change=m.change, reason=m.reason,
        at=m.created_at.strftime("%Y-%m-%d %H:%M")
    ) for m in rows])

@bp.route("/purchases", methods=["POST"])
@login_required
def add_purchase():
    d = request.get_json() or {}
    product_id = d.get("product_id")
    qty = int(d.get("qty", 0))
    supplier_id = d.get("supplier_id")
    cost_price = float(d.get("cost_price", 0))
    if qty <= 0:
        return jsonify(error="Qty must be > 0"), 400
    p = db.get_or_404(Product, product_id)
    p.stock += qty
    if cost_price:
        p.cost_price = cost_price
    if supplier_id:
        p.supplier_id = supplier_id
    db.session.add(StockMovement(product_id=p.id, change=qty, reason="restock"))
    db.session.commit()
    return jsonify(ok=True, product=dict(id=p.id, name=p.name, stock=p.stock)), 201
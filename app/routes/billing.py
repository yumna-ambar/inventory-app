from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from ..models import db, Sale, SaleItem, Product, Customer, StockMovement
from datetime import datetime

bp = Blueprint("billing", __name__, url_prefix="/api")

def gen_invoice():
    last = Sale.query.order_by(Sale.id.desc()).first()
    num = (last.id + 1) if last else 1
    return f"INV-{num:06d}"

@bp.route("/cart/checkout", methods=["POST"])
@login_required
def checkout():
    d = request.get_json() or {}
    items = d.get("items", [])
    customer_id = d.get("customer_id")
    discount = float(d.get("discount", 0))
    tax_pct = float(d.get("tax_pct", 0))
    payment_method = d.get("payment_method", "cash")

    if not items:
        return jsonify(error="Cart empty"), 400

    # Validate stock
    for it in items:
        p = db.get_or_404(Product, it["product_id"])
        if p.stock < it["qty"]:
            return jsonify(error=f"Not enough stock for {p.name}"), 400

    subtotal = sum(it["qty"] * it["price"] for it in items)
    discount_amt = subtotal * discount / 100
    taxable = subtotal - discount_amt
    tax_amt = taxable * tax_pct / 100
    total = taxable + tax_amt

    invoice_no = gen_invoice()
    sale = Sale(
        invoice_no=invoice_no,
        customer_id=customer_id if customer_id else None,
        user_id=current_user.id,
        subtotal=subtotal,
        discount=discount_amt,
        tax=tax_amt,
        total=total,
        payment_method=payment_method
    )
    db.session.add(sale)
    db.session.flush()

    for it in items:
        p = db.get_or_404(Product, it["product_id"])
        line_total = it["qty"] * it["price"]
        si = SaleItem(
            sale_id=sale.id,
            product_id=p.id,
            qty=it["qty"],
            price=it["price"],
            line_total=line_total
        )
        db.session.add(si)
        p.stock -= it["qty"]
        db.session.add(StockMovement(
            product_id=p.id, change=-it["qty"], reason="sale"
        ))

    db.session.commit()
    return jsonify(ok=True, invoice=invoice_no, total=total, sale_id=sale.id)

@bp.route("/sales", methods=["GET"])
@login_required
def list_sales():
    page = request.args.get("page", 1, type=int)
    per = request.args.get("per", 20, type=int)
    q = Sale.query.order_by(Sale.created_at.desc())
    total = q.count()
    sales = q.offset((page-1)*per).limit(per).all()
    return jsonify(
        total=total,
        sales=[dict(
            id=s.id, invoice=s.invoice_no,
            customer=s.customer.name if s.customer else "Walk-in",
            total=s.total, method=s.payment_method,
            at=s.created_at.strftime("%Y-%m-%d %H:%M")
        ) for s in sales]
    )

@bp.route("/sales/<int:sid>", methods=["GET"])
@login_required
def get_sale(sid):
    s = db.get_or_404(Sale, sid)
    return jsonify(
        id=s.id, invoice=s.invoice_no,
        customer=dict(id=s.customer.id, name=s.customer.name) if s.customer else None,
        subtotal=s.subtotal, discount=s.discount, tax=s.tax, total=s.total,
        payment_method=s.payment_method,
        created_at=s.created_at.strftime("%Y-%m-%d %H:%M"),
        items=[dict(
            product=i.product.name, sku=i.product.sku,
            qty=i.qty, price=i.price, line_total=i.line_total
        ) for i in s.items]
    )
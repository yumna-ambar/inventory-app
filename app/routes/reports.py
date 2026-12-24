from flask import Blueprint, request, jsonify, Response
from flask_login import login_required
from ..models import db, Sale, SaleItem, Product, Customer, Category
from datetime import datetime, timedelta
from sqlalchemy import func, extract
import csv
import io

bp = Blueprint("reports", __name__, url_prefix="/api")

@bp.route("/dashboard", methods=["GET"])
@login_required
def dashboard():
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)

    # Today
    today_sales = db.session.query(func.sum(Sale.total)).filter(
        func.date(Sale.created_at) == today
    ).scalar() or 0
    today_count = Sale.query.filter(func.date(Sale.created_at) == today).count()

    # Week
    week_sales = db.session.query(func.sum(Sale.total)).filter(
        Sale.created_at >= week_ago
    ).scalar() or 0

    # Month
    month_sales = db.session.query(func.sum(Sale.total)).filter(
        Sale.created_at >= month_ago
    ).scalar() or 0

    # Total products, low stock
    total_products = Product.query.count()
    low_stock = Product.query.filter(Product.stock <= Product.reorder_level).count()

    # Last 7 days trend
    trend = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        total = db.session.query(func.sum(Sale.total)).filter(
            func.date(Sale.created_at) == day
        ).scalar() or 0
        trend.append({"date": day.strftime("%a"), "total": float(total)})

    # Top sellers (last 30 days)
    top = db.session.query(
        Product.name, Product.sku,
        func.sum(SaleItem.qty).label("qty"),
        func.sum(SaleItem.line_total).label("revenue")
    ).join(SaleItem).join(Sale).filter(
        Sale.created_at >= month_ago
    ).group_by(Product.id).order_by(func.sum(SaleItem.qty).desc()).limit(10).all()
    top_sellers = [{"name": t.name, "sku": t.sku, "qty": int(t.qty), "revenue": float(t.revenue)} for t in top]

    # Category breakdown
    cats = db.session.query(
        Product.category_id, func.sum(SaleItem.line_total).label("revenue")
    ).join(SaleItem).join(Sale).filter(Sale.created_at >= month_ago).group_by(Product.category_id).all()
    cat_names = dict(db.session.query(Category.id, Category.name).all())
    cat_data = [{"category": cat_names.get(c.category_id, "Uncategorized"), "revenue": float(c.revenue)} for c in cats]

    # Recent sales
    recent = Sale.query.order_by(Sale.created_at.desc()).limit(10).all()
    recent_sales = [dict(
        id=s.id, invoice=s.invoice_no,
        customer=s.customer.name if s.customer else "Walk-in",
        total=s.total, method=s.payment_method,
        at=s.created_at.strftime("%Y-%m-%d %H:%M")
    ) for s in recent]

    # Low stock items
    low_items = Product.query.filter(Product.stock <= Product.reorder_level).order_by(Product.stock).limit(10).all()
    low_stock_items = [dict(id=p.id, sku=p.sku, name=p.name, stock=p.stock, reorder=p.reorder_level) for p in low_items]

    return jsonify(
        today_sales=float(today_sales), today_count=today_count,
        week_sales=float(week_sales), month_sales=float(month_sales),
        total_products=total_products, low_stock=low_stock,
        trend=trend, top_sellers=top_sellers, cat_data=cat_data,
        recent_sales=recent_sales, low_stock_items=low_stock_items
    )

@bp.route("/reports/sales", methods=["GET"])
@login_required
def sales_report():
    period = request.args.get("period", "daily")  # daily, weekly, monthly
    days = int(request.args.get("days", 30))
    start = datetime.utcnow() - timedelta(days=days)

    if period == "daily":
        rows = db.session.query(
            func.date(Sale.created_at).label("day"),
            func.sum(Sale.total).label("total"),
            func.count(Sale.id).label("count")
        ).filter(Sale.created_at >= start).group_by(func.date(Sale.created_at)).all()
        data = [{"day": str(r.day), "total": float(r.total), "count": r.count} for r in rows]
    elif period == "weekly":
        rows = db.session.query(
            func.strftime("%Y-W%W", Sale.created_at).label("week"),
            func.sum(Sale.total).label("total"),
            func.count(Sale.id).label("count")
        ).filter(Sale.created_at >= start).group_by("week").all()
        data = [{"week": r.week, "total": float(r.total), "count": r.count} for r in rows]
    else:  # monthly
        rows = db.session.query(
            func.strftime("%Y-%m", Sale.created_at).label("month"),
            func.sum(Sale.total).label("total"),
            func.count(Sale.id).label("count")
        ).filter(Sale.created_at >= start).group_by("month").all()
        data = [{"month": r.month, "total": float(r.total), "count": r.count} for r in rows]

    return jsonify(data)

@bp.route("/reports/profit", methods=["GET"])
@login_required
def profit_report():
    days = int(request.args.get("days", 30))
    start = datetime.utcnow() - timedelta(days=days)

    rows = db.session.query(
        Product.name, Product.sku,
        func.sum(SaleItem.qty).label("qty"),
        func.sum(SaleItem.line_total).label("revenue"),
        func.sum(Product.cost_price * SaleItem.qty).label("cost")
    ).join(SaleItem).join(Sale).filter(Sale.created_at >= start).group_by(Product.id).all()

    data = []
    for r in rows:
        revenue = float(r.revenue or 0)
        cost = float(r.cost or 0)
        data.append({
            "name": r.name, "sku": r.sku, "qty": int(r.qty or 0),
            "revenue": revenue, "cost": cost, "profit": revenue - cost
        })
    return jsonify(data)

@bp.route("/export/<report_type>", methods=["GET"])
@login_required
def export_csv(report_type):
    days = int(request.args.get("days", 30))
    start = datetime.utcnow() - timedelta(days=days)

    output = io.StringIO()
    writer = csv.writer(output)

    if report_type == "sales":
        writer.writerow(["Date", "Invoice", "Customer", "Total", "Payment"])
        rows = Sale.query.filter(Sale.created_at >= start).order_by(Sale.created_at.desc()).all()
        for s in rows:
            writer.writerow([s.created_at.strftime("%Y-%m-%d"), s.invoice_no,
                           s.customer.name if s.customer else "Walk-in", s.total, s.payment_method])
    elif report_type == "products":
        writer.writerow(["SKU", "Name", "Category", "Stock", "Price", "Cost", "Reorder"])
        rows = Product.query.all()
        for p in rows:
            writer.writerow([p.sku, p.name, p.category.name if p.category else "", p.stock, p.price, p.cost_price, p.reorder_level])
    elif report_type == "profit":
        rows = db.session.query(
            Product.name, Product.sku,
            func.sum(SaleItem.qty).label("qty"),
            func.sum(SaleItem.line_total).label("revenue"),
            func.sum(Product.cost_price * SaleItem.qty).label("cost")
        ).join(SaleItem).join(Sale).filter(Sale.created_at >= start).group_by(Product.id).all()
        writer.writerow(["Product", "SKU", "Qty Sold", "Revenue", "Cost", "Profit"])
        for r in rows:
            rev = float(r.revenue or 0)
            cst = float(r.cost or 0)
            writer.writerow([r.name, r.sku, int(r.qty or 0), rev, cst, rev - cst])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={report_type}_{datetime.utcnow().strftime('%Y%m%d')}.csv"}
    )

@bp.route("/reports/profit-summary", methods=["GET"])
@login_required
def profit_summary():
    days = request.args.get("days", 30, type=int)
    start = datetime.utcnow() - timedelta(days=days)
    rows = db.session.query(
        Product.name, Product.sku, Category.name.label("cat"),
        func.sum(SaleItem.qty), func.sum(SaleItem.line_total), func.sum(Product.cost_price * SaleItem.qty)
    ).select_from(SaleItem).join(Product, Product.id == SaleItem.product_id).join(Sale, Sale.id == SaleItem.sale_id)\
     .outerjoin(Category, Category.id == Product.category_id).filter(Sale.created_at >= start).group_by(Product.id).all()
    prods, cats = [], {}
    for n, sku, cat, q, rev, cost in rows:
        rev, cost = float(rev or 0), float(cost or 0)
        prods.append(dict(name=n, sku=sku, category=cat or "Uncategorized", qty=int(q or 0), revenue=rev, cost=cost,
                          profit=rev - cost, margin=round((rev - cost) / rev * 100, 1) if rev else 0))
        c = cats.setdefault(cat or "Uncategorized", dict(category=cat or "Uncategorized", revenue=0, cost=0))
        c["revenue"] += rev; c["cost"] += cost
    for c in cats.values():
        c["profit"] = c["revenue"] - c["cost"]; c["margin"] = round(c["profit"] / c["revenue"] * 100, 1) if c["revenue"] else 0
    R = sum(p["revenue"] for p in prods); C = sum(p["cost"] for p in prods)
    return jsonify(revenue=R, cost=C, profit=R - C, margin=round((R - C) / R * 100, 1) if R else 0,
                   products=sorted(prods, key=lambda x: -x["profit"]), categories=list(cats.values()))

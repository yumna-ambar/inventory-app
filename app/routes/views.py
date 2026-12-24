from flask import Blueprint, render_template, redirect, url_for, request
from flask_login import login_required, current_user
from ..models import db, Sale, SaleItem, Product, Customer

bp = Blueprint("views", __name__)

@bp.route("/")
def index():
    return redirect(url_for("views.dashboard"))

@bp.route("/login")
def login():
    if current_user.is_authenticated:
        return redirect(url_for("views.dashboard"))
    return render_template("login.html")

@bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", today=request.args.get("today", ""))

@bp.route("/inventory")
@login_required
def inventory():
    edit_id = request.args.get("edit", type=int)
    return render_template("inventory.html", edit_id=edit_id)

@bp.route("/billing")
@login_required
def billing():
    return render_template("billing.html")

@bp.route("/customers")
@login_required
def customers():
    edit_id = request.args.get("edit", type=int)
    return render_template("people.html", kind="customers", title="Customers")

@bp.route("/suppliers")
@login_required
def suppliers():
    return render_template("people.html", kind="suppliers", title="Suppliers")

@bp.route("/purchases")
@login_required
def purchases():
    return render_template("purchases.html")

@bp.route("/reports")
@login_required
def reports():
    return render_template("reports.html")

@bp.route("/alerts")
@login_required
def alerts():
    return render_template("alerts.html")

@bp.route("/settings")
@login_required
def settings():
    return render_template("settings.html")

@bp.route("/invoice/<invoice_no>")
@login_required
def invoice(invoice_no):
    sale = Sale.query.filter_by(invoice_no=invoice_no).first_or_404()
    shop_name = "My Shop"  # Could load from settings
    return render_template("invoice.html", sale=sale, shop_name=shop_name)

@bp.route("/profit")
@login_required
def profit():
    return render_template("profit.html")

@bp.route("/heatmap")
@login_required
def heatmap():
    return render_template("heatmap.html")

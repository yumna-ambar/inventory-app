import random
from datetime import datetime, timedelta
from app import create_app
from app.models import db, Category, Supplier, Customer, Product, Sale, SaleItem, StockMovement, User

app = create_app()

with app.app_context():
    # Clear existing data (except admin user)
    SaleItem.query.delete()
    Sale.query.delete()
    StockMovement.query.delete()
    Product.query.delete()
    Category.query.delete()
    Supplier.query.delete()
    Customer.query.delete()
    db.session.commit()

    # Categories
    cats = ["Electronics", "Clothing", "Groceries", "Stationery", "Home & Kitchen"]
    cat_objs = []
    for c in cats:
        co = Category(name=c)
        db.session.add(co)
        cat_objs.append(co)
    db.session.commit()

    # Suppliers
    sup_data = [
        ("TechDistributors", "9876543210", "tech@dist.com"),
        ("FashionWholesale", "9876543211", "fashion@wholesale.com"),
        ("GroceryMart", "9876543212", "grocery@mart.com"),
        ("OfficeSupplyCo", "9876543213", "office@supply.com"),
        ("HomeEssentials", "9876543214", "home@essentials.com"),
    ]
    sup_objs = []
    for name, phone, email in sup_data:
        s = Supplier(name=name, phone=phone, email=email)
        db.session.add(s)
        sup_objs.append(s)
    db.session.commit()

    # Customers
    cust_data = [
        ("Rajesh Kumar", "9988776655", "rajesh@email.com"),
        ("Priya Sharma", "9988776656", "priya@email.com"),
        ("Amit Singh", "9988776657", "amit@email.com"),
        ("Sunita Devi", "9988776658", "sunita@email.com"),
        ("Walk-in Customer", "", ""),
    ]
    cust_objs = []
    for name, phone, email in cust_data:
        c = Customer(name=name, phone=phone, email=email)
        db.session.add(c)
        cust_objs.append(c)
    db.session.commit()

    # Products (25 items)
    products_data = [
        # Electronics
        ("ELC-001", "Wireless Mouse", 0, 299, 799, 15, "pcs"),
        ("ELC-002", "USB Keyboard", 0, 499, 1299, 10, "pcs"),
        ("ELC-003", "32GB USB Drive", 0, 249, 599, 20, "pcs"),
        ("ELC-004", "Phone Charger", 0, 199, 449, 25, "pcs"),
        ("ELC-005", "Earbuds", 0, 599, 1499, 12, "pcs"),
        # Clothing
        ("CLT-001", "Cotton T-Shirt", 1, 199, 499, 30, "pcs"),
        ("CLT-002", "Denim Jeans", 1, 499, 1199, 18, "pcs"),
        ("CLT-003", "Hoodie", 1, 399, 899, 15, "pcs"),
        ("CLT-004", "Formal Shirt", 1, 299, 699, 22, "pcs"),
        ("CLT-005", "Sports Shorts", 1, 149, 349, 25, "pcs"),
        # Groceries
        ("GRO-001", "Basmati Rice 5kg", 2, 199, 399, 50, "kg"),
        ("GRO-002", "Wheat Flour 10kg", 2, 180, 350, 40, "kg"),
        ("GRO-003", "Sunflower Oil 1L", 2, 110, 160, 35, "L"),
        ("GRO-004", "Sugar 1kg", 2, 38, 45, 60, "kg"),
        ("GRO-005", "Tea Powder 250g", 2, 85, 120, 30, "pcs"),
        # Stationery
        ("STN-001", "A4 Paper Rim", 3, 180, 299, 25, "rim"),
        ("STN-002", "Blue Pen Pack", 3, 25, 60, 100, "pack"),
        ("STN-003", "Notebook 200pg", 3, 45, 99, 50, "pcs"),
        ("STN-004", "Stapler", 3, 80, 150, 20, "pcs"),
        ("STN-005", "Highlighter Set", 3, 60, 120, 30, "set"),
        # Home & Kitchen
        ("HKT-001", "Pressure Cooker 5L", 4, 899, 1799, 8, "pcs"),
        ("HKT-002", "Non-stick Pan", 4, 349, 699, 12, "pcs"),
        ("HKT-003", "Dinner Set 12pcs", 4, 799, 1599, 6, "set"),
        ("HKT-004", "Water Bottle 1L", 4, 89, 199, 40, "pcs"),
        ("HKT-005", "LED Bulb 9W", 4, 45, 99, 50, "pcs"),
    ]

    prod_objs = []
    for sku, name, cat_idx, cost, price, stock, unit in products_data:
        p = Product(
            sku=sku, name=name, category_id=cat_objs[cat_idx].id,
            supplier_id=sup_objs[cat_idx % len(sup_objs)].id,
            cost_price=cost, price=price, stock=stock,
            reorder_level=random.randint(5, 15), unit=unit
        )
        db.session.add(p)
        prod_objs.append(p)
    db.session.commit()

    # Add opening stock movements
    for p in prod_objs:
        if p.stock > 0:
            db.session.add(StockMovement(product_id=p.id, change=p.stock, reason="opening"))
    db.session.commit()

    # Generate 30 days of sales
    today = datetime.utcnow()
    for day_offset in range(30):
        sale_date = today - timedelta(days=day_offset)
        # Random number of sales per day (1-8)
        num_sales = random.randint(1, 8)
        for _ in range(num_sales):
            # Pick random customer (80% walk-in)
            customer = random.choice(cust_objs) if random.random() > 0.2 else None
            # Pick 1-5 random products
            num_items = random.randint(1, 5)
            sale_items = random.sample(prod_objs, min(num_items, len(prod_objs)))

            items_data = []
            subtotal = 0
            for p in sale_items:
                if p.stock <= 0:
                    continue
                qty = random.randint(1, min(5, p.stock))
                line_total = qty * p.price
                items_data.append((p, qty, p.price, line_total))
                subtotal += line_total

            if not items_data:
                continue

            discount_pct = random.choice([0, 0, 0, 5, 10])  # mostly no discount
            discount = subtotal * discount_pct / 100
            tax_pct = 18
            taxable = subtotal - discount
            tax = taxable * tax_pct / 100
            total = taxable + tax

            invoice_no = f"INV-{(day_offset*100 + _):06d}"
            sale = Sale(
                invoice_no=invoice_no,
                customer_id=customer.id if customer else None,
                user_id=1,  # admin
                subtotal=subtotal,
                discount=discount,
                tax=tax,
                total=total,
                payment_method=random.choice(["cash", "card", "upi"]),
                created_at=sale_date.replace(hour=random.randint(9, 20), minute=random.randint(0, 59))
            )
            db.session.add(sale)
            db.session.flush()

            for p, qty, price, line_total in items_data:
                si = SaleItem(sale_id=sale.id, product_id=p.id, qty=qty, price=price, line_total=line_total)
                db.session.add(si)
                p.stock -= qty
                db.session.add(StockMovement(product_id=p.id, change=-qty, reason="sale"))

    db.session.commit()
    print("Seed data created successfully!")
    print(f"Categories: {len(cat_objs)}")
    print(f"Suppliers: {len(sup_objs)}")
    print(f"Customers: {len(cust_objs)}")
    print(f"Products: {len(prod_objs)}")
    print(f"Sales: ~{30 * 4} records")
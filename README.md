# Smart Inventory & Billing System
A Flask-powered web app that helps small shops manage stock, billing and purchases, with live reports on sales and profit.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0+-black?style=flat-square&logo=flask)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

## 📌 Problem Statement
Small shop owners often track stock on paper or in scattered spreadsheets — running out of fast-selling items, over-buying slow ones, and never knowing their real profit. This tool provides a simple system that:

- Tracks products, categories and stock levels in one place
- Creates invoices with discounts and tax at the billing counter
- Alerts the owner when items fall below their reorder level
- Shows sales, profit and busy-hour reports at a glance

## ✨ Features

| Feature | Description |
|---|---|
| 📊 Dashboard | Overview of sales, stock and key numbers |
| 📦 Inventory | Add, edit and delete products with SKU, cost price, selling price and unit |
| 🧾 Billing | Cart checkout with discount, tax, payment method and printable invoice |
| 🛒 Purchases | Record stock bought from suppliers and update stock automatically |
| 👥 Customers & Suppliers | Maintain contact details for both |
| ⚠️ Low-Stock Alerts | Highlights products at or below their reorder level |
| 🔄 Stock History | Every sale, purchase and adjustment is logged as a stock movement |
| 💰 Profit Report | Profit based on cost price vs. selling price |
| 🔥 Sales Heatmap | See which days and hours are busiest |
| 📥 Export | Download reports as CSV |
| 🔐 Login & Users | Owner login with user management and shop settings |

## 🗂️ Project Structure

```
inventory-app/
│
├── run.py               # App entry point
├── config.py            # Configuration (env-based)
├── seed.py              # Demo data generator
├── requirements.txt     # Python dependencies
├── Procfile             # Production start command
├── render.yaml          # Render deployment config
├── README.md
├── .gitignore
│
└── app/
    ├── __init__.py      # App factory, blueprints, default admin
    ├── models.py        # Database models
    ├── routes/          # auth, inventory, billing, customers,
    │                    # purchases, reports, settings, views
    ├── templates/       # HTML pages (dashboard, billing, profit, heatmap...)
    └── static/          # CSS and JavaScript
```

## 🚀 Getting Started

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/inventory-app.git
cd inventory-app

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Load demo data
python seed.py

# 4. Run the app
python run.py
```

Open http://127.0.0.1:5000 and log in with `admin` / `admin123`.
**Change this password after your first login.**

### Environment Variables

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Session secret — required in production |
| `DATABASE_URL` | Optional Postgres URL (defaults to local SQLite) |

## ☁️ Deployment
Deploys to Render using the included `render.yaml` (New → Blueprint). For persistent data, attach a Postgres database and set `DATABASE_URL`.

## 🛠️ Tech Stack
- **Language:** Python 3.10+
- **Framework:** Flask, Flask-SQLAlchemy, Flask-Login
- **Database:** SQLite (local) / PostgreSQL (production)
- **Server:** Gunicorn

## 📄 License
This project is licensed under the MIT License.

*Track smart. Sell smart. Grow steady.*

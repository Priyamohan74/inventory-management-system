# 📦 InvenTrack — Inventory Management System
> Full-stack Python Flask + SQLite project for LinkedIn/Resume

---

## 🚀 Step-by-Step Implementation Guide

---

### STEP 1 — Install Python

1. Go to https://python.org/downloads
2. Download Python 3.10 or above
3. During installation → ✅ Check "Add Python to PATH"
4. Open Command Prompt / Terminal and verify:
   ```
   python --version
   ```

---

### STEP 2 — Set Up Project Folder

Open your terminal and run:

```bash
mkdir inventory_management
cd inventory_management
```

---

### STEP 3 — Create Virtual Environment

```bash
python -m venv venv
```

Activate it:

- **Windows:**
  ```bash
  venv\Scripts\activate
  ```
- **Mac/Linux:**
  ```bash
  source venv/bin/activate
  ```

You should see `(venv)` at the start of your terminal line.

---

### STEP 4 — Install Flask

```bash
pip install flask
```

Verify:
```bash
python -c "import flask; print(flask.__version__)"
```

---

### STEP 5 — Project Folder Structure

Create this exact folder structure:

```
inventory_management/
│
├── app.py                  ← Main Flask application
├── database.py             ← Database setup & seed data
├── requirements.txt        ← Dependencies list
│
├── instance/               ← SQLite DB stored here (auto-created)
│
└── templates/              ← All HTML pages
    ├── base.html           ← Sidebar layout (shared)
    ├── login.html          ← Login page
    ├── register.html       ← Register page
    ├── dashboard.html      ← Dashboard with charts
    ├── products.html       ← Product list + search
    ├── product_form.html   ← Add/Edit product form
    ├── transactions.html   ← Sales & purchase records
    └── reports.html        ← Business reports
```

Create templates folder:
```bash
mkdir templates
mkdir instance
```

---

### STEP 6 — Copy All Files

Copy each file provided in the zip/download into the correct location:

| File | Where to place |
|------|----------------|
| app.py | inventory_management/ |
| database.py | inventory_management/ |
| requirements.txt | inventory_management/ |
| base.html | templates/ |
| login.html | templates/ |
| register.html | templates/ |
| dashboard.html | templates/ |
| products.html | templates/ |
| product_form.html | templates/ |
| transactions.html | templates/ |
| reports.html | templates/ |

---

### STEP 7 — Run the Application

Make sure your virtual environment is active, then:

```bash
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

---

### STEP 8 — Open in Browser

Go to: **http://127.0.0.1:5000**

**Demo Login Credentials:**
```
Username: admin
Password: admin123
```

---

### STEP 9 — Explore All Features

| Feature | How to use |
|---------|-----------|
| Dashboard | Auto-loaded after login. Shows stats + charts |
| Add Product | Products → Add Product button |
| Edit/Delete | Products → Edit or Delete buttons in table |
| Search Products | Use search bar + category filter |
| Record Sale | Transactions → Select product → Sale → Submit |
| Record Purchase | Transactions → Select product → Purchase → Submit |
| View Reports | Reports page → See top products + revenue |
| Export CSV | Products or Transactions page → Export CSV button |
| Low Stock Alert | Dashboard shows items below minimum stock |
| Logout | Sidebar → Logout |

---

## 🗂️ How the Code Works

### app.py
- Flask application with all routes
- Login/Register with session-based authentication
- Dashboard pulls stats + chart data from SQLite
- Products: full CRUD (Create, Read, Update, Delete)
- Transactions: records sales/purchases, updates stock
- Reports: aggregates data
- CSV export using Python's built-in csv module

### database.py
- Creates SQLite tables: users, products, transactions
- Seeds admin account on first run
- Seeds 8 sample products + 20 demo transactions

### templates/
- base.html: dark sidebar layout shared by all pages
- login.html / register.html: full-page auth screens
- dashboard.html: stats cards + Chart.js line & doughnut charts
- products.html: searchable, filterable product table
- product_form.html: reusable add/edit form
- transactions.html: history table + live transaction form with AJAX price fetch
- reports.html: business summary + top products table

---

## 🛠️ Tech Stack (for LinkedIn/Resume)

| Layer | Technology |
|-------|-----------|
| Backend | Python, Flask |
| Database | SQLite (via Python sqlite3) |
| Frontend | HTML5, CSS3, JavaScript |
| UI Framework | Bootstrap 5 |
| Charts | Chart.js |
| Icons | Font Awesome 6 |
| Auth | Flask sessions |
| Export | Python csv module |

---

## 📝 How to Describe on LinkedIn

**Project Title:**
> InvenTrack — Inventory Management System

**Description:**
> Built a full-stack web application using Python Flask and SQLite for managing product inventory, sales, and purchase transactions. Features include user authentication, real-time dashboard with Chart.js analytics, low stock alerts, CSV export, and role-based access. Implemented complete CRUD operations with a responsive dark-themed UI.

**Skills to tag:**
Python · Flask · SQLite · HTML · CSS · JavaScript · Bootstrap · REST API · Web Development

---

## ❓ Common Issues & Fixes

**Problem:** `ModuleNotFoundError: No module named 'flask'`
**Fix:** Make sure virtual environment is active: `venv\Scripts\activate`

**Problem:** Port 5000 already in use
**Fix:** Change port in app.py: `app.run(debug=True, port=5001)`

**Problem:** Database not found
**Fix:** The `instance/` folder must exist. Run: `mkdir instance`

**Problem:** Templates not found
**Fix:** Make sure all HTML files are inside the `templates/` folder

---

## 🔮 Future Improvements (mention in interview)

- Add REST API with Flask-RESTful
- Switch to PostgreSQL for production
- Add PDF invoice generation
- Deploy on Render / Railway / AWS
- Add email notifications for low stock
- Add barcode scanner integration

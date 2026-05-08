from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from database import init_db, get_db
from functools import wraps
import csv
import io
from flask import Response
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = 'inventory_secret_key_2024'

# ─── Auth Decorator ───────────────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to continue.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ─── Auth Routes ──────────────────────────────────────────────────────────────
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE username=? AND password=?',
                          (username, password)).fetchone()
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f'Welcome back, {user["username"]}!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid credentials. Try again.', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email    = request.form['email']
        db = get_db()
        existing = db.execute('SELECT id FROM users WHERE username=?', (username,)).fetchone()
        if existing:
            flash('Username already taken.', 'danger')
        else:
            db.execute('INSERT INTO users (username, password, email, role) VALUES (?,?,?,?)',
                       (username, password, email, 'staff'))
            db.commit()
            flash('Account created! Please login.', 'success')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))

# ─── Dashboard ────────────────────────────────────────────────────────────────
@app.route('/dashboard')
@login_required
def dashboard():
    db = get_db()
    total_products  = db.execute('SELECT COUNT(*) as c FROM products').fetchone()['c']
    total_stock     = db.execute('SELECT SUM(quantity) as s FROM products').fetchone()['s'] or 0
    low_stock       = db.execute('SELECT COUNT(*) as c FROM products WHERE quantity <= min_stock').fetchone()['c']
    total_sales     = db.execute('SELECT COALESCE(SUM(total_price),0) as t FROM transactions WHERE type="sale"').fetchone()['t']
    recent_trans    = db.execute('''SELECT t.*, p.name as product_name FROM transactions t
                                   JOIN products p ON t.product_id=p.id
                                   ORDER BY t.date DESC LIMIT 5''').fetchall()
    low_items       = db.execute('SELECT * FROM products WHERE quantity <= min_stock ORDER BY quantity ASC LIMIT 5').fetchall()

    # Chart data - sales last 7 days
    sales_data = []
    labels = []
    for i in range(6, -1, -1):
        day = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        label = (datetime.now() - timedelta(days=i)).strftime('%b %d')
        result = db.execute(
            "SELECT COALESCE(SUM(total_price),0) as total FROM transactions WHERE type='sale' AND date(date)=?",
            (day,)).fetchone()
        sales_data.append(float(result['total']))
        labels.append(label)

    # Category distribution
    categories = db.execute('''SELECT category, SUM(quantity) as total 
                               FROM products GROUP BY category''').fetchall()

    return render_template('dashboard.html',
        total_products=total_products, total_stock=total_stock,
        low_stock=low_stock, total_sales=total_sales,
        recent_trans=recent_trans, low_items=low_items,
        sales_labels=labels, sales_data=sales_data,
        categories=categories)

# ─── Products ─────────────────────────────────────────────────────────────────
@app.route('/products')
@login_required
def products():
    db = get_db()
    search   = request.args.get('search', '')
    category = request.args.get('category', '')
    query    = 'SELECT * FROM products WHERE 1=1'
    params   = []
    if search:
        query += ' AND (name LIKE ? OR sku LIKE ?)'
        params += [f'%{search}%', f'%{search}%']
    if category:
        query += ' AND category=?'
        params.append(category)
    query += ' ORDER BY name'
    items = db.execute(query, params).fetchall()
    cats  = db.execute('SELECT DISTINCT category FROM products ORDER BY category').fetchall()
    return render_template('products.html', products=items, categories=cats,
                           search=search, selected_cat=category)

@app.route('/products/add', methods=['GET', 'POST'])
@login_required
def add_product():
    if request.method == 'POST':
        db = get_db()
        db.execute('''INSERT INTO products (name, sku, category, quantity, price, min_stock, description)
                      VALUES (?,?,?,?,?,?,?)''',
                   (request.form['name'], request.form['sku'], request.form['category'],
                    int(request.form['quantity']), float(request.form['price']),
                    int(request.form['min_stock']), request.form.get('description','')))
        db.commit()
        flash('Product added successfully!', 'success')
        return redirect(url_for('products'))
    return render_template('product_form.html', product=None, action='Add')

@app.route('/products/edit/<int:pid>', methods=['GET', 'POST'])
@login_required
def edit_product(pid):
    db = get_db()
    product = db.execute('SELECT * FROM products WHERE id=?', (pid,)).fetchone()
    if not product:
        flash('Product not found.', 'danger')
        return redirect(url_for('products'))
    if request.method == 'POST':
        db.execute('''UPDATE products SET name=?, sku=?, category=?, quantity=?,
                      price=?, min_stock=?, description=? WHERE id=?''',
                   (request.form['name'], request.form['sku'], request.form['category'],
                    int(request.form['quantity']), float(request.form['price']),
                    int(request.form['min_stock']), request.form.get('description',''), pid))
        db.commit()
        flash('Product updated!', 'success')
        return redirect(url_for('products'))
    return render_template('product_form.html', product=product, action='Edit')

@app.route('/products/delete/<int:pid>', methods=['POST'])
@login_required
def delete_product(pid):
    db = get_db()
    db.execute('DELETE FROM products WHERE id=?', (pid,))
    db.commit()
    flash('Product deleted.', 'warning')
    return redirect(url_for('products'))

# ─── Transactions ─────────────────────────────────────────────────────────────
@app.route('/transactions')
@login_required
def transactions():
    db = get_db()
    trans = db.execute('''SELECT t.*, p.name as product_name FROM transactions t
                          JOIN products p ON t.product_id=p.id
                          ORDER BY t.date DESC''').fetchall()
    products = db.execute('SELECT id, name, price FROM products ORDER BY name').fetchall()
    return render_template('transactions.html', transactions=trans, products=products)

@app.route('/transactions/add', methods=['POST'])
@login_required
def add_transaction():
    db       = get_db()
    pid      = int(request.form['product_id'])
    qty      = int(request.form['quantity'])
    ttype    = request.form['type']
    product  = db.execute('SELECT * FROM products WHERE id=?', (pid,)).fetchone()

    if not product:
        flash('Product not found.', 'danger')
        return redirect(url_for('transactions'))

    if ttype == 'sale' and product['quantity'] < qty:
        flash(f'Insufficient stock! Available: {product["quantity"]}', 'danger')
        return redirect(url_for('transactions'))

    total = product['price'] * qty
    db.execute('INSERT INTO transactions (product_id, type, quantity, total_price, date) VALUES (?,?,?,?,?)',
               (pid, ttype, qty, total, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))

    new_qty = product['quantity'] - qty if ttype == 'sale' else product['quantity'] + qty
    db.execute('UPDATE products SET quantity=? WHERE id=?', (new_qty, pid))
    db.commit()
    flash(f'{"Sale" if ttype=="sale" else "Purchase"} recorded successfully!', 'success')
    return redirect(url_for('transactions'))

# ─── Reports & CSV Export ─────────────────────────────────────────────────────
@app.route('/reports')
@login_required
def reports():
    db = get_db()
    total_sales = db.execute("SELECT COALESCE(SUM(total_price),0) as t FROM transactions WHERE type='sale'").fetchone()['t']
    total_purchase = db.execute("SELECT COALESCE(SUM(total_price),0) as t FROM transactions WHERE type='purchase'").fetchone()['t']
    top_products = db.execute('''SELECT p.name, SUM(t.quantity) as total_qty, SUM(t.total_price) as revenue
                                 FROM transactions t JOIN products p ON t.product_id=p.id
                                 WHERE t.type='sale' GROUP BY p.id ORDER BY revenue DESC LIMIT 5''').fetchall()
    stock_value = db.execute('SELECT COALESCE(SUM(quantity*price),0) as v FROM products').fetchone()['v']
    return render_template('reports.html',
        total_sales=total_sales, total_purchase=total_purchase,
        top_products=top_products, stock_value=stock_value)

@app.route('/export/products')
@login_required
def export_products():
    db = get_db()
    products = db.execute('SELECT name,sku,category,quantity,price,min_stock FROM products').fetchall()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Name','SKU','Category','Quantity','Price','Min Stock'])
    for p in products:
        writer.writerow([p['name'],p['sku'],p['category'],p['quantity'],p['price'],p['min_stock']])
    output.seek(0)
    return Response(output, mimetype='text/csv',
                    headers={'Content-Disposition': 'attachment; filename=products.csv'})

@app.route('/export/transactions')
@login_required
def export_transactions():
    db = get_db()
    trans = db.execute('''SELECT p.name, t.type, t.quantity, t.total_price, t.date
                          FROM transactions t JOIN products p ON t.product_id=p.id
                          ORDER BY t.date DESC''').fetchall()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Product','Type','Quantity','Total Price','Date'])
    for t in trans:
        writer.writerow([t['name'],t['type'],t['quantity'],t['total_price'],t['date']])
    output.seek(0)
    return Response(output, mimetype='text/csv',
                    headers={'Content-Disposition': 'attachment; filename=transactions.csv'})

# ─── API for AJAX ─────────────────────────────────────────────────────────────
@app.route('/api/product/<int:pid>')
@login_required
def api_product(pid):
    db = get_db()
    p = db.execute('SELECT * FROM products WHERE id=?', (pid,)).fetchone()
    if p:
        return jsonify({'price': p['price'], 'quantity': p['quantity'], 'name': p['name']})
    return jsonify({'error': 'Not found'}), 404

if __name__ == '__main__':
    init_db()
    app.run(debug=True)

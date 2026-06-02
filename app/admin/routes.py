from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.db import get_db

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def require_admin():
    return session.get('role') == 'admin'

@admin_bp.route('/')
def dashboard():
    if not require_admin():
        return redirect(url_for('auth.login'))
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS count FROM orders")
            orders_count = cur.fetchone()['count']
            cur.execute("SELECT COUNT(*) AS count FROM users")
            users_count = cur.fetchone()['count']
            cur.execute("SELECT COUNT(*) AS count FROM products")
            products_count = cur.fetchone()['count']
            cur.execute("SELECT * FROM orders ORDER BY created_at DESC LIMIT 10")
            recent_orders = cur.fetchall()
    finally:
        db.close()
    return render_template('admin/dashboard.html',
                           orders_count=orders_count,
                           users_count=users_count,
                           products_count=products_count,
                           recent_orders=recent_orders)

@admin_bp.route('/products')
def products():
    if not require_admin():
        return redirect(url_for('auth.login'))
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT p.*, c.name AS category FROM products p LEFT JOIN categories c ON p.category_id=c.id")
            products = cur.fetchall()
    finally:
        db.close()
    return render_template('admin/product_form.html', products=products, editing=None)

@admin_bp.route('/products/add', methods=['GET', 'POST'])
def add_product():
    if not require_admin():
        return redirect(url_for('auth.login'))
    if request.method == 'POST':
        name        = request.form['name']
        description = request.form['description']
        price       = request.form['price']
        stock       = request.form['stock']
        image_url   = request.form['image_url']
        category_id = request.form.get('category_id') or None
        db = get_db()
        try:
            with db.cursor() as cur:
                cur.execute("INSERT INTO products (name, description, price, stock, image_url, category_id) VALUES (%s,%s,%s,%s,%s,%s)",
                            (name, description, price, stock, image_url, category_id))
            db.commit()
            flash('Product added!', 'success')
        finally:
            db.close()
        return redirect(url_for('admin.products'))
    return render_template('admin/product_form.html', editing=None)

@admin_bp.route('/products/edit/<int:id>', methods=['GET', 'POST'])
def edit_product(id):
    if not require_admin():
        return redirect(url_for('auth.login'))
    db = get_db()
    try:
        if request.method == 'POST':
            name        = request.form['name']
            description = request.form['description']
            price       = request.form['price']
            stock       = request.form['stock']
            image_url   = request.form['image_url']
            with db.cursor() as cur:
                cur.execute("UPDATE products SET name=%s, description=%s, price=%s, stock=%s, image_url=%s WHERE id=%s",
                            (name, description, price, stock, image_url, id))
            db.commit()
            flash('Product updated!', 'success')
            return redirect(url_for('admin.products'))
        with db.cursor() as cur:
            cur.execute("SELECT * FROM products WHERE id=%s", (id,))
            product = cur.fetchone()
    finally:
        db.close()
    return render_template('admin/product_form.html', editing=product)

@admin_bp.route('/products/delete/<int:id>', methods=['POST'])
def delete_product(id):
    if not require_admin():
        return redirect(url_for('auth.login'))
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("DELETE FROM products WHERE id=%s", (id,))
        db.commit()
        flash('Product deleted.', 'info')
    finally:
        db.close()
    return redirect(url_for('admin.products'))

@admin_bp.route('/orders')
def orders():
    if not require_admin():
        return redirect(url_for('auth.login'))
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT o.*, u.name AS customer FROM orders o JOIN users u ON o.user_id=u.id ORDER BY o.created_at DESC")
            orders = cur.fetchall()
    finally:
        db.close()
    return render_template('admin/dashboard.html', recent_orders=orders)

@admin_bp.route('/orders/<int:id>/status', methods=['POST'])
def update_order_status(id):
    if not require_admin():
        return redirect(url_for('auth.login'))
    status = request.form['status']
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("UPDATE orders SET status=%s WHERE id=%s", (status, id))
        db.commit()
        flash('Order status updated.', 'success')
    finally:
        db.close()
    return redirect(url_for('admin.orders'))

@admin_bp.route('/messages')
def messages():
    if not require_admin():
        return redirect(url_for('auth.login'))
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM contact_messages ORDER BY created_at DESC")
            messages = cur.fetchall()
            cur.execute("UPDATE contact_messages SET is_read=1")
        db.commit()
    finally:
        db.close()
    return render_template('admin/messages.html', messages=messages)

from flask import Blueprint, render_template, session, redirect, url_for
from app.db import get_db

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/orders')
def orders():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM orders WHERE user_id=%s ORDER BY created_at DESC", (session['user_id'],))
            orders = cur.fetchall()
    finally:
        db.close()
    return render_template('orders/orders.html', orders=orders)

@orders_bp.route('/orders/<int:id>')
def order_detail(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM orders WHERE id=%s AND user_id=%s", (id, session['user_id']))
            order = cur.fetchone()
            cur.execute("""SELECT oi.*, p.name, p.image_url FROM order_items oi
                           JOIN products p ON oi.product_id=p.id
                           WHERE oi.order_id=%s""", (id,))
            items = cur.fetchall()
    finally:
        db.close()
    return render_template('orders/order_detail.html', order=order, items=items)

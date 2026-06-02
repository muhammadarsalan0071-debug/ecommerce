from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.db import get_db

cart_bp = Blueprint('cart', __name__)

def require_login():
    return 'user_id' in session

@cart_bp.route('/cart')
def view_cart():
    if not require_login():
        return redirect(url_for('auth.login'))
    user_id = session['user_id']
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("""SELECT ci.id, ci.quantity, p.name, p.price, p.image_url,
                           (ci.quantity * p.price) AS subtotal
                           FROM cart_items ci JOIN products p ON ci.product_id=p.id
                           WHERE ci.user_id=%s""", (user_id,))
            items = cur.fetchall()
        total = sum(i['subtotal'] for i in items)
    finally:
        db.close()
    return render_template('cart/cart.html', items=items, total=total)

@cart_bp.route('/cart/add', methods=['POST'])
def add_to_cart():
    if not require_login():
        return redirect(url_for('auth.login'))
    product_id = request.form['product_id']
    quantity   = int(request.form.get('quantity', 1))
    user_id    = session['user_id']

    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM cart_items WHERE user_id=%s AND product_id=%s", (user_id, product_id))
            existing = cur.fetchone()
            if existing:
                cur.execute("UPDATE cart_items SET quantity=quantity+%s WHERE id=%s", (quantity, existing['id']))
            else:
                cur.execute("INSERT INTO cart_items (user_id, product_id, quantity) VALUES (%s,%s,%s)", (user_id, product_id, quantity))
        db.commit()
        flash('Added to cart!', 'success')
    finally:
        db.close()
    return redirect(url_for('cart.view_cart'))

@cart_bp.route('/cart/remove', methods=['POST'])
def remove_from_cart():
    if not require_login():
        return redirect(url_for('auth.login'))
    cart_id = request.form['cart_id']
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("DELETE FROM cart_items WHERE id=%s AND user_id=%s", (cart_id, session['user_id']))
        db.commit()
    finally:
        db.close()
    return redirect(url_for('cart.view_cart'))

@cart_bp.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if not require_login():
        return redirect(url_for('auth.login'))
    user_id = session['user_id']
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("""SELECT ci.quantity, p.price, p.id AS product_id
                           FROM cart_items ci JOIN products p ON ci.product_id=p.id
                           WHERE ci.user_id=%s""", (user_id,))
            items = cur.fetchall()

        if not items:
            flash('Your cart is empty.', 'warning')
            return redirect(url_for('cart.view_cart'))

        if request.method == 'POST':
            total = sum(i['quantity'] * i['price'] for i in items)
            with db.cursor() as cur:
                cur.execute("INSERT INTO orders (user_id, total) VALUES (%s,%s)", (user_id, total))
                order_id = cur.lastrowid
                for item in items:
                    cur.execute("INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (%s,%s,%s,%s)",
                                (order_id, item['product_id'], item['quantity'], item['price']))
                cur.execute("DELETE FROM cart_items WHERE user_id=%s", (user_id,))
            db.commit()
            flash('Order placed successfully!', 'success')
            return redirect(url_for('orders.order_detail', id=order_id))

        total = sum(i['quantity'] * i['price'] for i in items)
    finally:
        db.close()
    return render_template('cart/checkout.html', items=items, total=total)

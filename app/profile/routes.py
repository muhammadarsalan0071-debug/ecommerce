import bcrypt
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.db import get_db

profile_bp = Blueprint('profile', __name__)

def login_required_custom():
    if not session.get('user_id'):
        flash('Please login first.', 'danger')
        return False
    return True

# ── View Profile ─────────────────────────────────────────────────────────────
@profile_bp.route('/profile')
def view():
    if not login_required_custom(): return redirect(url_for('auth.login'))
    uid = session['user_id']
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE id=%s", (uid,))
            user = cur.fetchone()
            cur.execute("""SELECT o.*, COUNT(oi.id) AS item_count
                           FROM orders o LEFT JOIN order_items oi ON oi.order_id=o.id
                           WHERE o.user_id=%s GROUP BY o.id
                           ORDER BY o.created_at DESC LIMIT 5""", (uid,))
            recent_orders = cur.fetchall()
            cur.execute("""SELECT w.id AS wish_id, p.*,
                           COALESCE(AVG(r.rating),0) AS avg_rating
                           FROM wishlist w JOIN products p ON w.product_id=p.id
                           LEFT JOIN reviews r ON r.product_id=p.id
                           WHERE w.user_id=%s GROUP BY w.id, p.id""", (uid,))
            wishlist = cur.fetchall()
            cur.execute("SELECT COUNT(*) AS cnt FROM orders WHERE user_id=%s", (uid,))
            orders_count = cur.fetchone()['cnt']
            cur.execute("SELECT COUNT(*) AS cnt FROM reviews WHERE user_id=%s", (uid,))
            reviews_count = cur.fetchone()['cnt']
            cur.execute("SELECT COUNT(*) AS cnt FROM wishlist WHERE user_id=%s", (uid,))
            wishlist_count = cur.fetchone()['cnt']
    finally:
        db.close()
    return render_template('profile/view.html', user=user,
                           recent_orders=recent_orders, wishlist=wishlist,
                           orders_count=orders_count, reviews_count=reviews_count,
                           wishlist_count=wishlist_count)

# ── Edit Profile ─────────────────────────────────────────────────────────────
@profile_bp.route('/profile/edit', methods=['GET', 'POST'])
def edit():
    if not login_required_custom(): return redirect(url_for('auth.login'))
    uid = session['user_id']
    db = get_db()
    try:
        if request.method == 'POST':
            name  = request.form['name'].strip()
            phone = request.form.get('phone', '').strip()
            city  = request.form.get('city', '').strip()
            address = request.form.get('address', '').strip()
            with db.cursor() as cur:
                cur.execute("""UPDATE users SET name=%s, phone=%s, city=%s, address=%s
                               WHERE id=%s""", (name, phone, city, address, uid))
            db.commit()
            session['user_name'] = name
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('profile.view'))
        with db.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE id=%s", (uid,))
            user = cur.fetchone()
    finally:
        db.close()
    return render_template('profile/edit.html', user=user)

# ── Change Password ──────────────────────────────────────────────────────────
@profile_bp.route('/profile/change-password', methods=['POST'])
def change_password():
    if not login_required_custom(): return redirect(url_for('auth.login'))
    current  = request.form['current_password']
    new_pass = request.form['new_password']
    confirm  = request.form['confirm_password']

    if new_pass != confirm:
        flash('New passwords do not match.', 'danger')
        return redirect(url_for('profile.edit'))

    uid = session['user_id']
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT password FROM users WHERE id=%s", (uid,))
            user = cur.fetchone()
        if not bcrypt.checkpw(current.encode(), user['password'].encode()):
            flash('Current password is incorrect.', 'danger')
            return redirect(url_for('profile.edit'))
        hashed = bcrypt.hashpw(new_pass.encode(), bcrypt.gensalt()).decode()
        with db.cursor() as cur:
            cur.execute("UPDATE users SET password=%s WHERE id=%s", (hashed, uid))
        db.commit()
        flash('Password changed successfully!', 'success')
    finally:
        db.close()
    return redirect(url_for('profile.view'))

# ── Remove from Wishlist ─────────────────────────────────────────────────────
@profile_bp.route('/profile/wishlist/remove/<int:wish_id>', methods=['POST'])
def remove_wishlist(wish_id):
    if not login_required_custom(): return redirect(url_for('auth.login'))
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("DELETE FROM wishlist WHERE id=%s AND user_id=%s",
                        (wish_id, session['user_id']))
        db.commit()
        flash('Removed from wishlist.', 'info')
    finally:
        db.close()
    return redirect(url_for('profile.view'))

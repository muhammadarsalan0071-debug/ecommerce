from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.db import get_db

products_bp = Blueprint('products', __name__)

# ── Home / Shop listing ──────────────────────────────────────────────────────
@products_bp.route('/')
@products_bp.route('/products')
def index():
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("""SELECT p.*, c.name AS category,
                           COALESCE(AVG(r.rating),0) AS avg_rating,
                           COUNT(r.id) AS review_count
                           FROM products p
                           LEFT JOIN categories c ON p.category_id=c.id
                           LEFT JOIN reviews r ON r.product_id=p.id
                           GROUP BY p.id""")
            products = cur.fetchall()
            cur.execute("SELECT * FROM categories")
            categories = cur.fetchall()
    finally:
        db.close()
    return render_template('products/index.html', products=products, categories=categories)

# ── Product Detail ───────────────────────────────────────────────────────────
@products_bp.route('/product/<int:id>')
def detail(id):
    db = get_db()
    try:
        with db.cursor() as cur:
            # Main product
            cur.execute("""SELECT p.*, c.name AS category,
                           COALESCE(AVG(r.rating),0) AS avg_rating,
                           COUNT(r.id) AS review_count
                           FROM products p
                           LEFT JOIN categories c ON p.category_id=c.id
                           LEFT JOIN reviews r ON r.product_id=p.id
                           WHERE p.id=%s GROUP BY p.id""", (id,))
            product = cur.fetchone()
            if not product:
                flash('Product not found.', 'danger')
                return redirect(url_for('products.index'))

            # Product images
            cur.execute("SELECT * FROM product_images WHERE product_id=%s ORDER BY sort_order", (id,))
            images = cur.fetchall()

            # Reviews with user name
            cur.execute("""SELECT r.*, u.name AS user_name
                           FROM reviews r JOIN users u ON r.user_id=u.id
                           WHERE r.product_id=%s ORDER BY r.created_at DESC""", (id,))
            reviews = cur.fetchall()

            # Check if current user already reviewed
            user_reviewed = False
            if session.get('user_id'):
                cur.execute("SELECT id FROM reviews WHERE product_id=%s AND user_id=%s",
                            (id, session['user_id']))
                user_reviewed = bool(cur.fetchone())

            # Related products (same category, exclude current)
            cur.execute("""SELECT p.*, COALESCE(AVG(r2.rating),0) AS avg_rating
                           FROM products p LEFT JOIN reviews r2 ON r2.product_id=p.id
                           WHERE p.category_id=%s AND p.id != %s
                           GROUP BY p.id LIMIT 4""",
                        (product['category_id'], id))
            related = cur.fetchall()

            # Wishlist check
            in_wishlist = False
            if session.get('user_id'):
                cur.execute("SELECT id FROM wishlist WHERE user_id=%s AND product_id=%s",
                            (session['user_id'], id))
                in_wishlist = bool(cur.fetchone())

    finally:
        db.close()
    return render_template('products/detail.html',
                           product=product, images=images,
                           reviews=reviews, user_reviewed=user_reviewed,
                           related=related, in_wishlist=in_wishlist)

# ── Submit Review ────────────────────────────────────────────────────────────
@products_bp.route('/product/<int:id>/review', methods=['POST'])
def submit_review(id):
    if not session.get('user_id'):
        flash('Login to submit a review.', 'danger')
        return redirect(url_for('auth.login'))
    rating  = int(request.form['rating'])
    comment = request.form.get('comment', '').strip()
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT id FROM reviews WHERE product_id=%s AND user_id=%s",
                        (id, session['user_id']))
            if cur.fetchone():
                flash('You have already reviewed this product.', 'warning')
            else:
                cur.execute("""INSERT INTO reviews (product_id, user_id, rating, comment)
                               VALUES (%s,%s,%s,%s)""",
                            (id, session['user_id'], rating, comment))
                db.commit()
                flash('Review submitted! Thank you.', 'success')
    finally:
        db.close()
    return redirect(url_for('products.detail', id=id))

# ── Toggle Wishlist ──────────────────────────────────────────────────────────
@products_bp.route('/wishlist/toggle/<int:product_id>', methods=['POST'])
def toggle_wishlist(product_id):
    if not session.get('user_id'):
        flash('Login to use wishlist.', 'danger')
        return redirect(url_for('auth.login'))
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT id FROM wishlist WHERE user_id=%s AND product_id=%s",
                        (session['user_id'], product_id))
            existing = cur.fetchone()
            if existing:
                cur.execute("DELETE FROM wishlist WHERE id=%s", (existing['id'],))
                flash('Removed from wishlist.', 'info')
            else:
                cur.execute("INSERT INTO wishlist (user_id, product_id) VALUES (%s,%s)",
                            (session['user_id'], product_id))
                flash('Added to wishlist! ♥', 'success')
        db.commit()
    finally:
        db.close()
    return redirect(url_for('products.detail', id=product_id))

# ── Search ───────────────────────────────────────────────────────────────────
@products_bp.route('/search')
def search():
    q    = request.args.get('q', '')
    cat  = request.args.get('cat', '')
    sort = request.args.get('sort', 'newest')
    db = get_db()
    try:
        with db.cursor() as cur:
            sql = """SELECT p.*, c.name AS category,
                     COALESCE(AVG(r.rating),0) AS avg_rating,
                     COUNT(r.id) AS review_count
                     FROM products p
                     LEFT JOIN categories c ON p.category_id=c.id
                     LEFT JOIN reviews r ON r.product_id=p.id
                     WHERE (p.name LIKE %s OR p.description LIKE %s)"""
            params = [f'%{q}%', f'%{q}%']
            if cat:
                sql += " AND c.name LIKE %s"
                params.append(f'%{cat}%')
            sql += " GROUP BY p.id"
            if sort == 'price_asc':   sql += " ORDER BY p.price ASC"
            elif sort == 'price_desc': sql += " ORDER BY p.price DESC"
            elif sort == 'rating':     sql += " ORDER BY avg_rating DESC"
            else:                      sql += " ORDER BY p.id DESC"
            cur.execute(sql, params)
            products = cur.fetchall()
            cur.execute("SELECT * FROM categories")
            categories = cur.fetchall()
    finally:
        db.close()
    return render_template('products/index.html', products=products,
                           categories=categories, query=q, sort=sort)

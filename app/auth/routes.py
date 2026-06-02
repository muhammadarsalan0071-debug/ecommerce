import bcrypt, random, string
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required
from flask_mail import Message
from app import mail
from app.db import get_db

auth_bp = Blueprint('auth', __name__)

# ── Signup ──────────────────────────────────────────────────────────────────
@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name     = request.form['name']
        email    = request.form['email']
        password = request.form['password']

        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

        db = get_db()
        try:
            with db.cursor() as cur:
                cur.execute("INSERT INTO users (name, email, password) VALUES (%s,%s,%s)",
                            (name, email, hashed))
            db.commit()
            flash('Account created! Please login.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            flash('Email already exists.', 'danger')
        finally:
            db.close()

    return render_template('auth/signup.html')

# ── Login ────────────────────────────────────────────────────────────────────
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form['email']
        password = request.form['password']

        db = get_db()
        try:
            with db.cursor() as cur:
                cur.execute("SELECT * FROM users WHERE email=%s", (email,))
                user = cur.fetchone()

            if user and bcrypt.checkpw(password.encode(), user['password'].encode()):
                session['user_id']   = user['id']
                session['user_name'] = user['name']
                session['role']      = user['role']
                flash(f"Welcome back, {user['name']}!", 'success')
                return redirect(url_for('products.index'))
            else:
                flash('Invalid email or password.', 'danger')
        finally:
            db.close()

    return render_template('auth/login.html')

# ── Logout ───────────────────────────────────────────────────────────────────
@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Logged out.', 'info')
    return redirect(url_for('auth.login'))

# ── Forgot Password ──────────────────────────────────────────────────────────
@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        otp   = ''.join(random.choices(string.digits, k=6))
        expiry = datetime.now() + timedelta(minutes=15)

        db = get_db()
        try:
            with db.cursor() as cur:
                cur.execute("UPDATE users SET otp=%s, otp_expiry=%s WHERE email=%s",
                            (otp, expiry, email))
            db.commit()

            msg = Message('Password Reset OTP', recipients=[email])
            msg.body = f'Your OTP is: {otp}\nValid for 15 minutes.'
            mail.send(msg)
            flash('OTP sent to your email.', 'success')
            return redirect(url_for('auth.reset_password', email=email))
        finally:
            db.close()

    return render_template('auth/forgot.html')

# ── Reset Password ───────────────────────────────────────────────────────────
@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    email = request.args.get('email') or request.form.get('email')

    if request.method == 'POST':
        otp          = request.form['otp']
        new_password = request.form['password']

        db = get_db()
        try:
            with db.cursor() as cur:
                cur.execute("SELECT * FROM users WHERE email=%s", (email,))
                user = cur.fetchone()

            if user and user['otp'] == otp and user['otp_expiry'] > datetime.now():
                hashed = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt()).decode()
                with db.cursor() as cur:
                    cur.execute("UPDATE users SET password=%s, otp=NULL, otp_expiry=NULL WHERE email=%s",
                                (hashed, email))
                db.commit()
                flash('Password reset! Please login.', 'success')
                return redirect(url_for('auth.login'))
            else:
                flash('Invalid or expired OTP.', 'danger')
        finally:
            db.close()

    return render_template('auth/reset.html', email=email)

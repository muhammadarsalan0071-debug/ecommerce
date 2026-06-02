from flask import Blueprint, render_template, request, flash, redirect, url_for
from app.db import get_db

contact_bp = Blueprint('contact', __name__)

@contact_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name    = request.form['name'].strip()
        email   = request.form['email'].strip()
        subject = request.form['subject'].strip()
        message = request.form['message'].strip()
        db = get_db()
        try:
            with db.cursor() as cur:
                cur.execute("""INSERT INTO contact_messages (name, email, subject, message)
                               VALUES (%s,%s,%s,%s)""", (name, email, subject, message))
            db.commit()
            flash('Message sent! We will get back to you within 24 hours.', 'success')
        except Exception:
            flash('Something went wrong. Please try again.', 'danger')
        finally:
            db.close()
        return redirect(url_for('contact.contact'))
    return render_template('contact/contact.html')

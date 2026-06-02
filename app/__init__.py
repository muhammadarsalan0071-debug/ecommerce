from flask import Flask, session
from flask_mail import Mail
from flask_login import LoginManager, UserMixin
from .config import Config

mail = Mail()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'

class User(UserMixin):
    def __init__(self, id, name, email, role):
        self.id    = id
        self.name  = name
        self.email = email
        self.role  = role

@login_manager.user_loader
def load_user(user_id):
    from .db import get_db
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE id=%s", (user_id,))
            u = cur.fetchone()
        if u:
            return User(u['id'], u['name'], u['email'], u['role'])
    finally:
        db.close()
    return None

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    mail.init_app(app)
    login_manager.init_app(app)

    from .auth.routes     import auth_bp
    from .products.routes import products_bp
    from .cart.routes     import cart_bp
    from .orders.routes   import orders_bp
    from .admin.routes    import admin_bp
    from .profile.routes  import profile_bp
    from .contact.routes  import contact_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(contact_bp)

    return app

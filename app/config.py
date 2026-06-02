import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-change-this')

    # MySQL / XAMPP
    DB_HOST     = 'localhost'
    DB_USER     = 'root'
    DB_PASSWORD = ''          # XAMPP default is empty
    DB_NAME     = 'ecommerce'

    # Flask-Mail (Gmail SMTP)
    MAIL_SERVER         = 'smtp.gmail.com'
    MAIL_PORT           = 587
    MAIL_USE_TLS        = True
    MAIL_USERNAME       = os.environ.get('MAIL_USERNAME', 'your@gmail.com')
    MAIL_PASSWORD       = os.environ.get('MAIL_PASSWORD', 'your-app-password')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_USERNAME', 'your@gmail.com')

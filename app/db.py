import pymysql
from flask import current_app

def get_db():
    """Open a new DB connection for the current request."""
    conn = pymysql.connect(
        host=current_app.config['DB_HOST'],
        user=current_app.config['DB_USER'],
        password=current_app.config['DB_PASSWORD'],
        database=current_app.config['DB_NAME'],
        cursorclass=pymysql.cursors.DictCursor
    )
    return conn

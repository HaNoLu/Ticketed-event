import os
from flask import Flask
from flask_cors import CORS

from backend.src.routes.booking_routes import booking_bp
from backend.src.routes.page_routes import page_bp
from models import db
from routes.event_routes import event_bp
from routes.admin_routes import admin_bp
from routes.organizer_routes import organizer_bp
from routes.api_auth_routes import api_auth_bp

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, '../../frontend/src/templates')
STATIC_DIR = os.path.join(BASE_DIR, '../../frontend/src')

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR, static_url_path='')
app.secret_key = 'super_secret_key_for_session'

# CẤU HÌNH DATABASE CHUẨN XÁC NẰM Ở ĐÂY
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:Admin%40123@localhost/dbticket'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app)
# Móc nối db vào app
db.init_app(app)

# Đăng ký blueprint vào app chính
app.register_blueprint(admin_bp)
app.register_blueprint(organizer_bp)
app.register_blueprint(api_auth_bp)
app.register_blueprint(event_bp)
app.register_blueprint(booking_bp)
app.register_blueprint(page_bp)
if __name__ == '__main__':
    app.run(debug=True, port=8000)
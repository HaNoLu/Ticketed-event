import os
from flask import Flask
# Import db từ models
from backend.src.models import db

# Nạp các blueprint
from routes.admin_routes import admin_bp
from routes.organizer_routes import organizer_bp
from routes.api_auth_routes import api_auth_bp

# Set up đường dẫn thư mục
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, '../../frontend/src/templates')
STATIC_DIR = os.path.join(BASE_DIR, '../../frontend/src')

# Khởi tạo Flask
app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR, static_url_path='')

# CẤU HÌNH DATABASE CHUẨN XÁC NẰM Ở ĐÂY
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:08032005@localhost/event'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Móc nối db vào app
db.init_app(app)

# Đăng ký blueprint vào app chính
app.register_blueprint(admin_bp)
app.register_blueprint(organizer_bp)
app.register_blueprint(api_auth_bp)

if __name__ == '__main__':
    app.run(debug=True, port=8000)
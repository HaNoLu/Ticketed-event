# File: backend/src/__init__.py
import os
from flask import Flask
from flask_jwt_extended import JWTManager
from models import db

jwt = JWTManager()

def create_app():
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    TEMPLATE_DIR = os.path.join(BASE_DIR, '../../frontend/src/templates')
    STATIC_DIR = os.path.join(BASE_DIR, '../../frontend/src')

    app = Flask(
        __name__,
        template_folder=TEMPLATE_DIR,
        static_folder=STATIC_DIR,
        static_url_path=''
    )
    app.secret_key = 'your_super_secret_unpredictable_key_here'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:Admin%40123@localhost/event'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = 'event_ticketing_super_secret'

    db.init_app(app)
    jwt.init_app(app)

    with app.app_context():
        import models

        from routes.admin_routes import admin_bp, admin_api_bp
        from routes.organizer_routes import organizer_bp
        from routes.api_auth_routes import api_auth_bp
        from routes.main_routes import main_bp
        from routes.event_routes import event_bp
        from routes.customer_routes import customer_bp
        from routes.booking_routes import booking_bp
        from routes.page_routes import page_bp

        try:
            app.register_blueprint(admin_bp)
            app.register_blueprint(organizer_bp)
            app.register_blueprint(api_auth_bp)
            app.register_blueprint(main_bp)
            app.register_blueprint(admin_api_bp)
            app.register_blueprint(event_bp)
            app.register_blueprint(customer_bp)
            app.register_blueprint(booking_bp)
            app.register_blueprint(page_bp)
        except Exception as e:
            pass 

    return app

# File: backend/src/__init__.py
import os

import yaml
from flask import Flask
from flask_jwt_extended import JWTManager
from flasgger import Swagger



from models import db

jwt = JWTManager()

def create_app(test_config=None):
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    TEMPLATE_DIR = os.path.join(BASE_DIR, '../../frontend/src/templates')
    STATIC_DIR = os.path.join(BASE_DIR, '../../frontend/src')

    app = Flask(
        __name__,
        template_folder=TEMPLATE_DIR,
        static_folder=STATIC_DIR,
        static_url_path=''
    )
    app.secret_key = 'mixi_gaming'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:08032005@localhost/event3'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = 'event_ticketing_super_secret'
    if test_config is not None:
        app.config.update(test_config)
    app.config['SWAGGER'] = {
        'title': 'TicketHub API Documentation',
        'uiversion': 3,
        'openapi': '3.0.0'
    }

    BASE_DIR = os.path.abspath(os.path.dirname(__file__))

    yaml_path = os.path.abspath(os.path.join(BASE_DIR, '../../docs/api/openapi.yaml'))

    if not os.path.exists(yaml_path):
        raise FileNotFoundError(f" LỖI TÌM ĐƯỜNG DẪN: Không thấy file YAML tại: {yaml_path}")

    with open(yaml_path, 'r', encoding='utf-8') as f:
        swagger_template = yaml.safe_load(f)

    Swagger(app, template=swagger_template)
    # ---------------------------------------


    db.init_app(app)
    jwt.init_app(app)

    with app.app_context():
        import models

        from routes.admin_routes import admin_bp, admin_api_bp
        from routes.organizer_routes import organizer_bp
        from routes.api_auth_routes import api_auth_bp
        from routes.main_routes import main_bp
        from routes.booking_routes import booking_bp
        from routes.customer_routes import customer_bp
        from routes.event_routes import event_bp

        try:
            app.register_blueprint(admin_bp)
            app.register_blueprint(organizer_bp)
            app.register_blueprint(api_auth_bp)
            app.register_blueprint(main_bp)
            app.register_blueprint(admin_api_bp)
            app.register_blueprint(booking_bp)
            app.register_blueprint(customer_bp)
            app.register_blueprint(event_bp)
        except Exception as e:
            pass 

    return app

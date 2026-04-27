import os
from flask import Flask
from flask_jwt_extended import JWTManager
from models import db
from dotenv import load_dotenv
from flasgger import Swagger

load_dotenv()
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

    # Nếu có test_config thì load vào app.config
    if test_config:
        app.config.update(test_config)

    swagger_config = {
        "headers": [],
        "specs": [{
            "endpoint": 'apispec',
            "route": '/apispec.json',
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/apidocs/"
    }
    swagger_template = {
        "swagger": "2.0",
        "info": {
            "title": "TicketHub API",
            "description": "RESTful API cho hệ thống đặt vé sự kiện TicketHub.",
            "version": "1.0.0"
        },
        "basePath": "/api/v1",
    }
    Swagger(app, config=swagger_config, template=swagger_template)

    app.secret_key = os.environ.get('SECRET_KEY', 'mixi_gaming')
    app.config['JWT_IDENTITY_CLAIM'] = 'identity'
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL',
                                                           'mysql+pymysql://root:08032005@localhost/event4')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY',
                                                  'xinchaoxinchaoxinchaoxinchaoxinchaoxinchaoxinchaoxinchaoxinchao')
    db.init_app(app)
    jwt.init_app(app)

    @jwt.user_identity_loader
    def user_identity_lookup(user_data):
        if isinstance(user_data, dict):
            return str(user_data.get('id'))
        return str(user_data)

    with app.app_context():
        import models
        from routes.admin_routes import admin_bp, admin_api_bp
        from routes.organizer_routes import organizer_bp
        from routes.api_auth_routes import api_auth_bp
        from routes.main_routes import main_bp
        from routes.booking_routes import booking_bp
        from routes.customer_routes import customer_bp
        from routes.event_routes import event_bp
        from routes.sepay_routes import sepay_bp

        try:
            app.register_blueprint(admin_bp)
            app.register_blueprint(organizer_bp)
            app.register_blueprint(api_auth_bp)
            app.register_blueprint(main_bp)
            app.register_blueprint(admin_api_bp)
            app.register_blueprint(booking_bp)
            app.register_blueprint(customer_bp)
            app.register_blueprint(event_bp)
            app.register_blueprint(sepay_bp)
        except Exception as e:
            print(f"Lỗi đăng ký blueprint: {e}")

    return app
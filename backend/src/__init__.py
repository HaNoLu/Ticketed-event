import os
from flask import Flask
from flask_jwt_extended import JWTManager

# IMPORT db TỪ MODELS
from backend.src.models import db

jwt = JWTManager()


def create_app():
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    TEMPLATE_DIR = os.path.join(BASE_DIR, '../../frontend/src/templates')
    STATIC_DIR = os.path.join(BASE_DIR, '../../frontend/src')

    app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR, static_url_path='')

    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:08032005@localhost/event'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = 'event_ticketing_super_secret'

    #db + jwt
    db.init_app(app)
    jwt.init_app(app)

    with app.app_context():
        # tránh loop  error
        from backend.src.routes.admin_routes import admin_bp, admin_api_bp
        from backend.src.routes.organizer_routes import organizer_bp
        from backend.src.routes.api_auth_routes import api_auth_bp
        from backend.src.routes.main_routes import  main_bp
        app.register_blueprint(admin_bp)
        app.register_blueprint(organizer_bp)
        app.register_blueprint(api_auth_bp)
        app.register_blueprint(main_bp)
        app.register_blueprint(admin_api_bp)

    return app
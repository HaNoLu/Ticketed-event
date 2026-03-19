import os
from flask import Flask

# nap cac blueprint tu thu muc routes
from routes.admin_routes import admin_bp
from routes.organizer_routes import organizer_bp

# set up duong dan thu muc
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, '../../frontend/src/templates')
STATIC_DIR = os.path.join(BASE_DIR, '../../frontend/src')

# khoi tao flask
app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR, static_url_path='')

# dang ky blueprint vao app chinh
app.register_blueprint(admin_bp)
app.register_blueprint(organizer_bp)

if __name__ == '__main__':
    app.run(debug=True, port=8000)
import  pytest
import os
import  sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend/src')))
from __init__ import create_app
from models import db

@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    with app.app_context():
        db.create_all() # Tạo bảng giả
        yield app
        db.drop_all()   # Xóa bảng sau khi test xong

@pytest.fixture
def client(app):
    return app.test_client() #giả lập trình duyệt
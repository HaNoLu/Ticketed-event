# File: tests/conftest.py
import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend/src')))

from __init__ import create_app
from models import db

@pytest.fixture
def app():
    # Mẹo cho local: Nếu chạy trên GitHub CI thì lấy biến môi trường
    # Còn chạy trên PyCharm local máy ông thì xài tạm SQLite trong RAM cho lẹ, khỏi tốn công bật MySQL
    db_url = os.environ.get(
        "TEST_DATABASE_URL",
        "sqlite:///:memory:"
    )

    # Truyền thẳng cấu hình Test vào lúc khởi tạo
    app = create_app(test_config={
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": db_url
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()
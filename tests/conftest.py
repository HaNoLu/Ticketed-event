import os
import sys
import pytest

# Trỏ đường dẫn vào thư mục backend/src
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend/src')))

from __init__ import create_app
from models import db


@pytest.fixture
def app():
    # 1. Lấy URL của Database
    db_url = os.environ.get(
        "TEST_DATABASE_URL",
        "mysql+pymysql://root:rootpassword@127.0.0.1:3306/tickethub_test"
    )

    # 2. Khởi tạo app (KHÔNG truyền dict vào đây)
    app = create_app()

    # 3. Ép cấu hình Test vào app vừa tạo
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": db_url
    })

    # 4. Tạo Database ảo trong ngữ cảnh của app
    with app.app_context():
        db.create_all()

        yield app  # Tạm dừng ở đây để các file test chạy

        # Dọn dẹp sau khi test xong
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Tạo một client giả lập trình duyệt để gọi API"""
    return app.test_client()
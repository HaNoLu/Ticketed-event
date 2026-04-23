import os
import pytest
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend/src')))

from __init__ import create_app
from models import db


@pytest.fixture
def app():
    app = create_app()

    db_url = os.environ.get("TEST_DATABASE_URL", "mysql+pymysql://root:root@localhost/tickethub_test")

    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": db_url
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()  # Xóa session sau khi test
        db.drop_all()

@pytest.fixture
def client(app):

    return app.test_client()
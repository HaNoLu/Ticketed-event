import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend/src')))

from __init__ import create_app
from models import db


@pytest.fixture
def app():
    db_url = os.environ.get("TEST_DATABASE_URL", "sqlite:///:memory:")

    app = create_app(test_config={
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": db_url,
        "SECRET_KEY": "test_secret",
        "JWT_SECRET_KEY": "test_jwt_secret"
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()

#python -m pytest tests/ -v
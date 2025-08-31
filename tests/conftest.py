import os
import pytest

from app import create_app
from app.extensions import db


@pytest.fixture()
def app():
    os.environ["FLASK_ENV"] = "test"
    os.environ["TEST_DATABASE_URL"] = "sqlite:///:memory:"
    application = create_app()
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


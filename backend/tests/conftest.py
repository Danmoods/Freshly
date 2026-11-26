import pytest

from app import create_app
from config import TestingConfig
from models import db, Customer


@pytest.fixture
def app():

    application = create_app(TestingConfig)

    with application.app_context():

        db.create_all()

        admin = Customer(
            full_name="Test Admin",
            phone_number="+254700000001",
            role="admin"
        )

        admin.set_password("TestAdmin123!")

        db.session.add(admin)
        db.session.commit()

    yield application

    with application.app_context():

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):

    return app.test_client()
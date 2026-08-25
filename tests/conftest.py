import pytest
import os
import tempfile
from app import create_app
from app.models import db, User, Complaint
from config import Config

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SECRET_KEY = 'test-secret-key-2026'
    WTF_CSRF_ENABLED = False

@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def runner(app):
    return app.test_cli_runner()

@pytest.fixture
def citizen_user(app):
    user = User(name='Test Citizen', email='testcitizen@example.com', role='citizen')
    user.set_password('Password123')
    db.session.add(user)
    db.session.commit()
    return user

@pytest.fixture
def officer_user(app):
    user = User(name='Test Officer', email='testofficer@city.gov', role='officer')
    user.set_password('OfficerPass123')
    db.session.add(user)
    db.session.commit()
    return user

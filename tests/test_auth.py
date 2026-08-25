import pytest
from app.models import User, db

def test_citizen_registration(client, app):
    """Test successful citizen registration."""
    response = client.post('/auth/register', data={
        'name': 'New Citizen',
        'email': 'newcitizen@example.com',
        'password': 'Password123',
        'confirm_password': 'Password123'
    }, follow_redirects=True)

    assert response.status_code == 200
    with app.app_context():
        user = User.query.filter_by(email='newcitizen@example.com').first()
        assert user is not None
        assert user.role == 'citizen'
        assert user.check_password('Password123') is True

def test_registration_password_mismatch(client):
    """Test registration error when passwords do not match."""
    response = client.post('/auth/register', data={
        'name': 'Mismatch User',
        'email': 'mismatch@example.com',
        'password': 'Password123',
        'confirm_password': 'DifferentPassword'
    })
    assert b'Passwords do not match' in response.data

def test_citizen_login_and_logout(client, citizen_user):
    """Test citizen login flow and logout."""
    # Login
    response = client.post('/auth/login', data={
        'email': 'testcitizen@example.com',
        'password': 'Password123'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Welcome back, Test Citizen!' in response.data

    # Logout
    logout_response = client.get('/auth/logout', follow_redirects=True)
    assert logout_response.status_code == 200
    assert b'logged out successfully' in logout_response.data

def test_officer_secure_login(client, officer_user, citizen_user):
    """Test secure government officer login portal with clearance code."""
    # 1. Deny citizen login attempt through Government portal
    denied_response = client.post('/auth/officer-login', data={
        'email': 'testcitizen@example.com',
        'password': 'Password123',
        'security_code': 'GOV-SEC-2026'
    })
    assert b'Access Denied' in denied_response.data

    # 2. Successful Government Officer authentication
    success_response = client.post('/auth/officer-login', data={
        'email': 'testofficer@city.gov',
        'password': 'OfficerPass123',
        'security_code': 'GOV-SEC-2026'
    }, follow_redirects=True)

    assert success_response.status_code == 200
    assert b'Officer Command Center' in success_response.data

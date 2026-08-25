import pytest
from app.models import Complaint, StatusHistory, db

def login_user_session(client, email, password):
    return client.post('/auth/login', data={
        'email': email,
        'password': password
    }, follow_redirects=True)

def test_complaint_submission(client, app, citizen_user):
    """Test citizen submitting a new civic complaint."""
    login_user_session(client, 'testcitizen@example.com', 'Password123')

    response = client.post('/complaint/submit', data={
        'category': 'Pothole',
        'description': 'Severe dangerous pothole causing vehicle hazard on main road',
        'latitude': '28.6139',
        'longitude': '77.2090',
        'address': 'Main Market Road'
    }, follow_redirects=True)

    assert response.status_code == 200
    with app.app_context():
        complaint = Complaint.query.filter_by(user_id=citizen_user.id).first()
        assert complaint is not None
        assert complaint.category == 'Pothole'
        assert complaint.status == 'Pending'
        assert complaint.priority in ['High', 'Medium', 'Low']

def test_officer_update_status(client, app, citizen_user, officer_user):
    """Test municipal officer updating complaint status to Resolved."""
    # Create complaint as citizen
    with app.app_context():
        c = Complaint(
            user_id=citizen_user.id,
            title="Broken Streetlight Issue",
            category="Broken Streetlight",
            description="Streetlight dark at night",
            latitude=28.6150,
            longitude=77.2100,
            status="Pending",
            priority="Medium"
        )
        db.session.add(c)
        db.session.commit()
        complaint_id = c.id

    # Login as Officer
    login_user_session(client, 'testofficer@city.gov', 'OfficerPass123')

    # Update status to In Progress
    response = client.post(f'/officer/complaint/{complaint_id}/update-status', data={
        'status': 'In Progress',
        'note': 'Repair crew dispatched to site.'
    }, follow_redirects=True)

    assert response.status_code == 200

    with app.app_context():
        updated_c = db.session.get(Complaint, complaint_id)
        assert updated_c.status == 'In Progress'
        assert len(updated_c.history) > 0

def test_officer_delete_complaint(client, app, citizen_user, officer_user):
    """Test municipal officer deleting a complaint item."""
    with app.app_context():
        c = Complaint(
            user_id=citizen_user.id,
            title="Temporary Test Complaint",
            category="Garbage",
            description="Test description for deletion",
            latitude=28.6150,
            longitude=77.2100,
            status="Pending",
            priority="Low"
        )
        db.session.add(c)
        db.session.commit()
        complaint_id = c.id

    login_user_session(client, 'testofficer@city.gov', 'OfficerPass123')
    response = client.post(f'/officer/complaint/{complaint_id}/delete', follow_redirects=True)
    assert response.status_code == 200

    with app.app_context():
        deleted_c = db.session.get(Complaint, complaint_id)
        assert deleted_c is None

def test_officer_remove_duplicates(client, app, citizen_user, officer_user):
    """Test municipal officer batch removing all present duplicate items."""
    with app.app_context():
        c1 = Complaint(
            user_id=citizen_user.id,
            title="Original Complaint",
            category="Pothole",
            description="Original main pothole",
            latitude=28.6139,
            longitude=77.2090,
            status="Pending",
            priority="High"
        )
        db.session.add(c1)
        db.session.flush()

        c2 = Complaint(
            user_id=citizen_user.id,
            title="Duplicate Complaint",
            category="Pothole",
            description="Duplicate pothole report",
            latitude=28.6140,
            longitude=77.2091,
            status="Pending",
            priority="High",
            duplicate_of_id=c1.id
        )
        db.session.add(c2)
        db.session.commit()
        c1_id = c1.id
        dup_id = c2.id

    login_user_session(client, 'testofficer@city.gov', 'OfficerPass123')
    response = client.post('/officer/remove-duplicates', follow_redirects=True)
    assert response.status_code == 200

    with app.app_context():
        dup_c = db.session.get(Complaint, dup_id)
        assert dup_c is None
        orig_c = db.session.get(Complaint, c1_id)
        assert orig_c is not None


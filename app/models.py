from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='citizen')  # 'citizen' or 'officer'
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    complaints = db.relationship('Complaint', backref='author', lazy=True, foreign_keys='Complaint.user_id')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_officer(self):
        return self.role == 'officer'

    def __repr__(self):
        return f'<User {self.email} ({self.role})>'


class Complaint(db.Model):
    __tablename__ = 'complaints'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(150), nullable=False, default='Civic Complaint')
    category = db.Column(db.String(50), nullable=False)  # Pothole, Garbage, Water Leak, Broken Streetlight, Stray Animal, Other
    description = db.Column(db.Text, nullable=False)
    image_path = db.Column(db.String(255), nullable=True)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    address = db.Column(db.String(255), nullable=True, default='Location tag on map')
    
    priority = db.Column(db.String(20), nullable=False, default='Medium')  # High, Medium, Low
    status = db.Column(db.String(30), nullable=False, default='Pending')    # Pending, In Progress, Resolved, Rejected
    
    duplicate_of_id = db.Column(db.Integer, db.ForeignKey('complaints.id'), nullable=True)
    
    resolution_notes = db.Column(db.Text, nullable=True)
    resolution_image = db.Column(db.String(255), nullable=True)
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Self-referential relationship for duplicates
    duplicates = db.relationship('Complaint', backref=db.backref('original_complaint', remote_side=[id]), lazy=True)
    
    # History and Feedback relationships
    history = db.relationship('StatusHistory', backref='complaint', lazy=True, cascade="all, delete-orphan", order_by="StatusHistory.timestamp.asc()")
    feedback = db.relationship('Feedback', backref='complaint', uselist=False, cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Complaint #{self.id} {self.category} - {self.status}>'


class StatusHistory(db.Model):
    __tablename__ = 'status_history'

    id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey('complaints.id'), nullable=False)
    status = db.Column(db.String(30), nullable=False)
    note = db.Column(db.Text, nullable=True)
    updated_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    updater = db.relationship('User', foreign_keys=[updated_by_id])

    def __repr__(self):
        return f'<StatusHistory Complaint #{self.complaint_id} -> {self.status}>'


class Feedback(db.Model):
    __tablename__ = 'feedbacks'

    id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey('complaints.id'), nullable=False, unique=True)
    rating = db.Column(db.Integer, nullable=False)  # 1 to 5
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Feedback Complaint #{self.complaint_id} Rating: {self.rating}>'

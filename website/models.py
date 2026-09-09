from . import db
from datetime import datetime

class Admin(db.Model):
    __tablename__ = 'admin'
    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


class Student(db.Model):
    __tablename__ = 'student'
    id           = db.Column(db.Integer, primary_key=True)
    name         = db.Column(db.String(100), nullable=False)
    email        = db.Column(db.String(100), unique=True, nullable=False)
    password     = db.Column(db.String(200), nullable=False)
    branch       = db.Column(db.String(50))
    cgpa         = db.Column(db.Float, default=0.0)
    phone        = db.Column(db.String(15))
    resume       = db.Column(db.String(200))           # stores filename
    is_active    = db.Column(db.Boolean, default=True) # admin can blacklist

    applications = db.relationship('Application', backref='student', lazy=True)


class Company(db.Model):
    __tablename__ = 'company'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    email       = db.Column(db.String(100), unique=True, nullable=False)
    password    = db.Column(db.String(200), nullable=False)
    hr_contact  = db.Column(db.String(100))
    website     = db.Column(db.String(200))
    description = db.Column(db.Text)
    is_approved = db.Column(db.Boolean, default=False)  # admin approves
    is_active   = db.Column(db.Boolean, default=True)   # admin can blacklist

    drives = db.relationship('PlacementDrive', backref='company', lazy=True)


class PlacementDrive(db.Model):
    __tablename__ = 'placement_drive'
    id                  = db.Column(db.Integer, primary_key=True)
    company_id          = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    job_title           = db.Column(db.String(100), nullable=False)
    job_description     = db.Column(db.Text)
    eligibility_criteria = db.Column(db.Text)
    salary              = db.Column(db.String(50))
    location            = db.Column(db.String(100))
    application_deadline = db.Column(db.Date)
    # Pending / Approved / Closed
    status              = db.Column(db.String(20), default='Pending')
    created_at          = db.Column(db.DateTime, default=datetime.utcnow)

    applications = db.relationship('Application', backref='drive', lazy=True)


class Application(db.Model):
    __tablename__ = 'application'
    id               = db.Column(db.Integer, primary_key=True)
    student_id       = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    drive_id         = db.Column(db.Integer, db.ForeignKey('placement_drive.id'), nullable=False)
    application_date = db.Column(db.DateTime, default=datetime.utcnow)
    # Applied / Shortlisted / Selected / Rejected
    status           = db.Column(db.String(20), default='Applied')

    # Prevent duplicate applications
    __table_args__ = (
        db.UniqueConstraint('student_id', 'drive_id', name='unique_application'),
    )
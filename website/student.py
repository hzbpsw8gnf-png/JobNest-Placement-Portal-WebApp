from flask import Blueprint, render_template, session, redirect, request, flash
from .models import Student, PlacementDrive, Application, Company
from . import db
import os
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash

student = Blueprint('student', __name__)

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'resumes')
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}

#  HELPERS
def get_current_student():
    return Student.query.get(session.get('user_id'))

def student_required():
    return session.get('role') != 'student'

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

#  DASHBOARD
@student.route('/student/dashboard')
def dashboard():
    if student_required():
        return redirect('/login')

    std = get_current_student()
    if not std or not std.is_active:
        session.clear()
        flash('Your account has been blacklisted.', 'error')
        return redirect('/login')

    # All approved drives student hasn't applied to yet
    applied_drive_ids = [a.drive_id for a in std.applications]

    available_drives = PlacementDrive.query.filter_by(
        status='Approved'
    ).filter(
        ~PlacementDrive.id.in_(applied_drive_ids)
    ).all()

    # Student's applications with drive + company info
    applications = Application.query.filter_by(
        student_id=std.id
    ).all()

    return render_template('student/dashboard.html',
        std              = std,
        available_drives = available_drives,
        applications     = applications
    )

#  VIEW DRIVE DETAILS
@student.route('/student/drive/<int:drive_id>')
def view_drive(drive_id):
    if student_required():
        return redirect('/login')

    drive   = PlacementDrive.query.get_or_404(drive_id)
    company = Company.query.get(drive.company_id)

    # Check if already applied
    std = get_current_student()
    already_applied = Application.query.filter_by(
        student_id=std.id,
        drive_id=drive_id
    ).first()

    return render_template('student/drive_detail.html',
        drive           = drive,
        company         = company,
        already_applied = already_applied
    )

#  APPLY FOR DRIVE
@student.route('/student/drive/apply/<int:drive_id>', methods=['POST'])
def apply_drive(drive_id):
    if student_required():
        return redirect('/login')

    std   = get_current_student()
    drive = PlacementDrive.query.get_or_404(drive_id)

    # Check drive is still approved
    if drive.status != 'Approved':
        flash('This drive is not accepting applications.', 'error')
        return redirect('/student/dashboard')

    # Prevent duplicate application
    existing = Application.query.filter_by(
        student_id=std.id,
        drive_id=drive_id
    ).first()
    if existing:
        flash('You have already applied for this drive.', 'error')
        return redirect('/student/dashboard')

    new_application = Application(
        student_id = std.id,
        drive_id   = drive_id,
        status     = 'Applied'
    )
    db.session.add(new_application)
    db.session.commit()
    flash('Application submitted successfully!', 'success')
    return redirect('/student/dashboard')

#  VIEW APPLICATION STATUS
@student.route('/student/applications')
def my_applications():
    if student_required():
        return redirect('/login')

    std          = get_current_student()
    applications = Application.query.filter_by(student_id=std.id).all()

    return render_template('student/applications.html',
        std          = std,
        applications = applications
    )

#  PLACEMENT HISTORY
@student.route('/student/history')
def placement_history():
    if student_required():
        return redirect('/login')

    std = get_current_student()

    # Only show Selected or Rejected — completed applications
    history = Application.query.filter_by(
        student_id=std.id
    ).filter(
        Application.status.in_(['Selected', 'Rejected', 'Shortlisted'])
    ).all()

    return render_template('student/history.html',
        std     = std,
        history = history
    )

#  EDIT PROFILE
@student.route('/student/profile/edit', methods=['GET', 'POST'])
def edit_profile():
    if student_required():
        return redirect('/login')

    std = get_current_student()

    if request.method == 'POST':
        std.name   = request.form.get('name')
        std.branch = request.form.get('branch')
        std.phone  = request.form.get('phone')
        cgpa       = request.form.get('cgpa')
        if cgpa:
            std.cgpa = float(cgpa)

        # Password change (optional)
        new_password = request.form.get('new_password')
        if new_password and len(new_password) >= 6:
            std.password = generate_password_hash(new_password, method='pbkdf2:sha256')

        # Resume upload
        if 'resume' in request.files:
            file = request.files['resume']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"student_{std.id}_{file.filename}")
                os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                std.resume = filename

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect('/student/dashboard')

    return render_template('student/edit_profile.html', std=std)

#  VIEW COMPANY PROFILE
@student.route('/student/company/<int:company_id>')
def view_company(company_id):
    if student_required():
        return redirect('/login')

    company = Company.query.get_or_404(company_id)
    drives  = PlacementDrive.query.filter_by(
        company_id=company_id,
        status='Approved'
    ).all()

    return render_template('student/company_profile.html',
        company = company,
        drives  = drives
    )
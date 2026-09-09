from flask import Blueprint, render_template, session, redirect, request, flash
from .models import Admin, Student, Company, PlacementDrive, Application
from . import db
from werkzeug.security import generate_password_hash

admin = Blueprint('admin', __name__)

#  HELPER - protect admin routes
def admin_required():
    return session.get('role') != 'admin'

#  DASHBOARD
@admin.route('/admin/dashboard')
def dashboard():
    if admin_required():
        return redirect('/login')

    total_students    = Student.query.count()
    total_companies   = Company.query.count()
    total_drives      = PlacementDrive.query.count()
    total_applications = Application.query.count()

    pending_companies = Company.query.filter_by(is_approved=False, is_active=True).all()
    pending_drives    = PlacementDrive.query.filter_by(status='Pending').all()

    search_query = request.args.get('search', '')
    students = Student.query.filter(
        Student.name.contains(search_query) | 
        Student.email.contains(search_query)
    ).all()
    companies = Company.query.filter(
        Company.name.contains(search_query)
    ).all()

    all_drives       = PlacementDrive.query.all()
    all_applications = Application.query.all()

    return render_template('admin/dashboard.html',
        total_students     = total_students,
        total_companies    = total_companies,
        total_drives       = total_drives,
        total_applications = total_applications,
        pending_companies  = pending_companies,
        pending_drives     = pending_drives,
        students           = students,
        companies          = companies,
        all_drives         = all_drives,
        all_applications   = all_applications,
        search_query       = search_query
    )

#  APPROVE / REJECT COMPANY
@admin.route('/admin/company/approve/<int:company_id>')
def approve_company(company_id):
    if admin_required():
        return redirect('/login')
    company = Company.query.get_or_404(company_id)
    company.is_approved = True
    db.session.commit()
    flash(f'{company.name} has been approved.', 'success')
    return redirect('/admin/dashboard')


@admin.route('/admin/company/reject/<int:company_id>')
def reject_company(company_id):
    if admin_required():
        return redirect('/login')
    company = Company.query.get_or_404(company_id)
    company.is_approved = False
    db.session.commit()
    flash(f'{company.name} has been rejected.', 'error')
    return redirect('/admin/dashboard')

#  BLACKLIST / ACTIVATE COMPANY
@admin.route('/admin/company/blacklist/<int:company_id>')
def blacklist_company(company_id):
    if admin_required():
        return redirect('/login')
    company = Company.query.get_or_404(company_id)
    company.is_active = False
    # Also close all their drives
    for drive in company.drives:
        drive.status = 'Closed'
    db.session.commit()
    flash(f'{company.name} has been blacklisted.', 'error')
    return redirect('/admin/dashboard')


@admin.route('/admin/company/activate/<int:company_id>')
def activate_company(company_id):
    if admin_required():
        return redirect('/login')
    company = Company.query.get_or_404(company_id)
    company.is_active = True
    db.session.commit()
    flash(f'{company.name} has been reactivated.', 'success')
    return redirect('/admin/dashboard')

#  APPROVE / REJECT PLACEMENT DRIVE
@admin.route('/admin/drive/approve/<int:drive_id>')
def approve_drive(drive_id):
    if admin_required():
        return redirect('/login')
    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = 'Approved'
    db.session.commit()
    flash(f'Drive "{drive.job_title}" approved.', 'success')
    return redirect('/admin/dashboard')


@admin.route('/admin/drive/reject/<int:drive_id>')
def reject_drive(drive_id):
    if admin_required():
        return redirect('/login')
    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = 'Rejected'
    db.session.commit()
    flash(f'Drive "{drive.job_title}" rejected.', 'error')
    return redirect('/admin/dashboard')

#  BLACKLIST / ACTIVATE STUDENT
@admin.route('/admin/student/blacklist/<int:student_id>')
def blacklist_student(student_id):
    if admin_required():
        return redirect('/login')
    student = Student.query.get_or_404(student_id)
    student.is_active = False
    db.session.commit()
    flash(f'{student.name} has been blacklisted.', 'error')
    return redirect('/admin/dashboard')


@admin.route('/admin/student/activate/<int:student_id>')
def activate_student(student_id):
    if admin_required():
        return redirect('/login')
    student = Student.query.get_or_404(student_id)
    student.is_active = True
    db.session.commit()
    flash(f'{student.name} has been reactivated.', 'success')
    return redirect('/admin/dashboard')

#  DELETE STUDENT
@admin.route('/admin/student/delete/<int:student_id>')
def delete_student(student_id):
    if admin_required():
        return redirect('/login')
    student = Student.query.get_or_404(student_id)
    # Delete their applications first
    Application.query.filter_by(student_id=student_id).delete()
    db.session.delete(student)
    db.session.commit()
    flash('Student deleted.', 'success')
    return redirect('/admin/dashboard')

#  DELETE COMPANY
@admin.route('/admin/company/delete/<int:company_id>')
def delete_company(company_id):
    if admin_required():
        return redirect('/login')
    company = Company.query.get_or_404(company_id)
    for drive in company.drives:
        Application.query.filter_by(drive_id=drive.id).delete()
        db.session.delete(drive)
    db.session.delete(company)
    db.session.commit()
    flash('Company deleted.', 'success')
    return redirect('/admin/dashboard')

#  SEED ADMIN (run once to create admin)
@admin.route('/admin/seed')
def seed_admin():
    existing = Admin.query.filter_by(username='admin').first()
    if not existing:
        new_admin = Admin(
            username = 'admin',
            password = generate_password_hash('admin123', method='pbkdf2:sha256')
        )
        db.session.add(new_admin)
        db.session.commit()
        return 'Admin created! Username: admin | Password: admin123'
    return 'Admin already exists.'
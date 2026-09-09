from flask import Blueprint, render_template, session, redirect, request, flash
from .models import Company, PlacementDrive, Application, Student
from . import db
from datetime import datetime

company = Blueprint('company', __name__)

#  HELPER
def get_current_company():
    return Company.query.get(session.get('user_id'))

def company_required():
    return session.get('role') != 'company'

#  DASHBOARD
@company.route('/company/dashboard')
def dashboard():
    if company_required():
        return redirect('/login')

    comp = get_current_company()
    if not comp or not comp.is_active:
        session.clear()
        flash('Your account has been blacklisted.', 'error')
        return redirect('/login')

    # Separate drives by status
    upcoming_drives = PlacementDrive.query.filter_by(
        company_id=comp.id
    ).filter(PlacementDrive.status != 'Closed').all()

    closed_drives = PlacementDrive.query.filter_by(
        company_id=comp.id,
        status='Closed'
    ).all()

    # Count applicants per drive
    drive_applicant_count = {}
    for drive in upcoming_drives + closed_drives:
        drive_applicant_count[drive.id] = Application.query.filter_by(
            drive_id=drive.id
        ).count()

    return render_template('company/dashboard.html',
        comp                 = comp,
        upcoming_drives      = upcoming_drives,
        closed_drives        = closed_drives,
        drive_applicant_count = drive_applicant_count
    )

#  CREATE DRIVE
@company.route('/company/drive/create', methods=['GET', 'POST'])
def create_drive():
    if company_required():
        return redirect('/login')

    comp = get_current_company()
    if not comp.is_approved:
        flash('You must be approved by admin to create drives.', 'error')
        return redirect('/company/dashboard')

    if request.method == 'POST':
        job_title            = request.form.get('job_title')
        job_description      = request.form.get('job_description')
        eligibility_criteria = request.form.get('eligibility_criteria')
        salary               = request.form.get('salary')
        location             = request.form.get('location')
        deadline_str         = request.form.get('application_deadline')

        deadline = None
        if deadline_str:
            deadline = datetime.strptime(deadline_str, '%Y-%m-%d').date()

        new_drive = PlacementDrive(
            company_id           = comp.id,
            job_title            = job_title,
            job_description      = job_description,
            eligibility_criteria = eligibility_criteria,
            salary               = salary,
            location             = location,
            application_deadline = deadline,
            status               = 'Pending'  # admin must approve
        )
        db.session.add(new_drive)
        db.session.commit()
        flash('Drive created! Waiting for admin approval.', 'success')
        return redirect('/company/dashboard')

    return render_template('company/create_drive.html', comp=comp)

#  EDIT DRIVE
@company.route('/company/drive/edit/<int:drive_id>', methods=['GET', 'POST'])
def edit_drive(drive_id):
    if company_required():
        return redirect('/login')

    comp  = get_current_company()
    drive = PlacementDrive.query.get_or_404(drive_id)

    # Make sure this drive belongs to this company
    if drive.company_id != comp.id:
        flash('Unauthorized.', 'error')
        return redirect('/company/dashboard')

    if request.method == 'POST':
        drive.job_title            = request.form.get('job_title')
        drive.job_description      = request.form.get('job_description')
        drive.eligibility_criteria = request.form.get('eligibility_criteria')
        drive.salary               = request.form.get('salary')
        drive.location             = request.form.get('location')
        deadline_str               = request.form.get('application_deadline')
        if deadline_str:
            drive.application_deadline = datetime.strptime(deadline_str, '%Y-%m-%d').date()
        drive.status = 'Pending'  # re-approval needed after edit
        db.session.commit()
        flash('Drive updated! Waiting for re-approval.', 'success')
        return redirect('/company/dashboard')

    return render_template('company/edit_drive.html', drive=drive, comp=comp)

#  CLOSE DRIVE
@company.route('/company/drive/close/<int:drive_id>')
def close_drive(drive_id):
    if company_required():
        return redirect('/login')

    comp  = get_current_company()
    drive = PlacementDrive.query.get_or_404(drive_id)

    if drive.company_id != comp.id:
        flash('Unauthorized.', 'error')
        return redirect('/company/dashboard')

    drive.status = 'Closed'
    db.session.commit()
    flash('Drive closed.', 'success')
    return redirect('/company/dashboard')

#  DELETE DRIVE
@company.route('/company/drive/delete/<int:drive_id>')
def delete_drive(drive_id):
    if company_required():
        return redirect('/login')

    comp  = get_current_company()
    drive = PlacementDrive.query.get_or_404(drive_id)

    if drive.company_id != comp.id:
        flash('Unauthorized.', 'error')
        return redirect('/company/dashboard')

    Application.query.filter_by(drive_id=drive.id).delete()
    db.session.delete(drive)
    db.session.commit()
    flash('Drive deleted.', 'success')
    return redirect('/company/dashboard')

#  VIEW APPLICATIONS FOR A DRIVE
@company.route('/company/drive/<int:drive_id>/applications')
def view_applications(drive_id):
    if company_required():
        return redirect('/login')

    comp  = get_current_company()
    drive = PlacementDrive.query.get_or_404(drive_id)

    if drive.company_id != comp.id:
        flash('Unauthorized.', 'error')
        return redirect('/company/dashboard')

    applications = Application.query.filter_by(drive_id=drive_id).all()

    return render_template('company/applications.html',
        drive        = drive,
        applications = applications,
        comp         = comp
    )

#  VIEW SINGLE STUDENT APPLICATION
@company.route('/company/application/<int:app_id>')
def view_student_application(app_id):
    if company_required():
        return redirect('/login')

    application = Application.query.get_or_404(app_id)
    student     = Student.query.get(application.student_id)
    drive       = PlacementDrive.query.get(application.drive_id)

    return render_template('company/student_application.html',
        application = application,
        student     = student,
        drive       = drive
    )

#  UPDATE APPLICATION STATUS
@company.route('/company/application/update/<int:app_id>', methods=['POST'])
def update_application_status(app_id):
    if company_required():
        return redirect('/login')

    application        = Application.query.get_or_404(app_id)
    new_status         = request.form.get('status')
    valid_statuses     = ['Applied', 'Shortlisted', 'Selected', 'Rejected']

    if new_status in valid_statuses:
        application.status = new_status
        db.session.commit()
        flash(f'Application status updated to {new_status}.', 'success')

    return redirect(f'/company/drive/{application.drive_id}/applications')
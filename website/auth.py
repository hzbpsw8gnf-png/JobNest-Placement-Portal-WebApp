from flask import Blueprint, render_template, request, redirect, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from .models import Admin, Student, Company
from . import db

auth = Blueprint('auth', __name__)

#  LOGIN 
@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form.get('email')
        password = request.form.get('password')
        role     = request.form.get('role')

        if role == 'admin':
            user = Admin.query.filter_by(username=email).first()
            if user and check_password_hash(user.password, password):
                session['user_id'] = user.id
                session['user_name'] = 'Admin'
                session['role']    = 'admin'
                return redirect('/admin/dashboard')
            flash('Invalid admin credentials', 'error')

        elif role == 'student':
            user = Student.query.filter_by(email=email).first()
            if user and check_password_hash(user.password, password):
                if not user.is_active:
                    flash('Your account has been blacklisted.', 'error')
                    return redirect('/login')
                session['user_id'] = user.id
                session['user_name'] = user.name
                session['role']    = 'student'
                return redirect('/student/dashboard')
            flash('Invalid student credentials', 'error')

        elif role == 'company':
            user = Company.query.filter_by(email=email).first()
            if user and check_password_hash(user.password, password):
                if not user.is_active:
                    flash('Your account has been blacklisted.', 'error')
                    return redirect('/login')
                if not user.is_approved:
                    flash('Your company is pending admin approval.', 'warning')
                    return redirect('/login')
                session['user_id'] = user.id
                session['user_name'] = user.name
                session['role']    = 'company'
                return redirect('/company/dashboard')
            flash('Invalid company credentials', 'error')

    return render_template('auth/login.html')

#  SIGN UP CHOICE
@auth.route('/sign-up', methods=['GET', 'POST'])
def sign_up():
    if request.method == 'POST':
        role = request.form.get('role')
        if role == 'student':
            return redirect('/student/register')
        elif role == 'company':
            return redirect('/company/register')
        flash('Please select a role before signing up.', 'error')
    return render_template('auth/sign-up.html')

#  STUDENT REGISTER
@auth.route('/student/register', methods=['GET', 'POST'])
def student_register():
    if request.method == 'POST':
        name     = request.form.get('name')
        email    = request.form.get('email')
        password = request.form.get('password')
        branch   = request.form.get('branch')
        phone    = request.form.get('phone')
        cgpa     = request.form.get('cgpa')

        # Check if email already exists
        existing = Student.query.filter_by(email=email).first()
        if existing:
            flash('Email already registered!', 'error')
            return redirect('/student/register')

        new_student = Student(
            name     = name,
            email    = email,
            password = generate_password_hash(password, method='pbkdf2:sha256'),
            branch   = branch,
            phone    = phone,
            cgpa     = float(cgpa) if cgpa else 0.0
        )
        db.session.add(new_student)
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect('/login')

    return render_template('auth/student_register.html')

#  COMPANY REGISTER
@auth.route('/company/register', methods=['GET', 'POST'])
def company_register():
    if request.method == 'POST':
        name       = request.form.get('name')
        email      = request.form.get('email')
        password   = request.form.get('password')
        hr_contact = request.form.get('hr_contact')
        website    = request.form.get('website')
        description = request.form.get('description')

        existing = Company.query.filter_by(email=email).first()
        if existing:
            flash('Email already registered!', 'error')
            return redirect('/company/register')

        new_company = Company(
            name        = name,
            email       = email,
            password    = generate_password_hash(password, method='pbkdf2:sha256'),
            hr_contact  = hr_contact,
            website     = website,
            description = description
            # is_approved defaults to False — admin must approve
        )
        db.session.add(new_company)
        db.session.commit()
        flash('Registration submitted! Wait for admin approval.', 'success')
        return redirect('/login')

    return render_template('auth/company_register.html')

#  LOGOUT
@auth.route('/logout')
def logout():
    session.clear()
    return redirect('/login')
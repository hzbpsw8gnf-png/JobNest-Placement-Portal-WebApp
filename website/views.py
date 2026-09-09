from flask import Blueprint, render_template, redirect, session

views = Blueprint('views', __name__)


@views.route('/')
def home():
    # If already logged in, redirect to their dashboard
    role = session.get('role')
    if role == 'admin':
        return redirect('/admin/dashboard')
    elif role == 'student':
        return redirect('/student/dashboard')
    elif role == 'company':
        return redirect('/company/dashboard')

    return redirect('/login')
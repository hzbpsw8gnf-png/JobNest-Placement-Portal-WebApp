from flask import Flask 
from flask_sqlalchemy import SQLAlchemy
from os import path
from werkzeug.security import generate_password_hash

db = SQLAlchemy()
DB_NAME = "database.db"

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'kv@123'
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_NAME}'
    db.init_app(app)

    from .views import views
    from .admin import admin
    from .company import company
    from .student import student
    from .auth import auth

    app.register_blueprint(views, url_prefix='/')
    app.register_blueprint(admin, url_prefix='/')
    app.register_blueprint(company, url_prefix='/')
    app.register_blueprint(student, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/')

    create_database(app)
    return app

def create_database(app):
    from .models import Admin, Student, Company, PlacementDrive, Application

    db_created = False
    if not path.exists(f'instance/{DB_NAME}'):
        db_created = True
    with app.app_context():
        db.create_all()
        if db_created:
            print('Created Database!')
        if Admin.query.count() == 0:
            default_admin = Admin(
                username='admin',
                password=generate_password_hash('admin123', method='pbkdf2:sha256')
            )
            db.session.add(default_admin)
            db.session.commit()
            print('Seeded default admin: username=admin, password=admin123')
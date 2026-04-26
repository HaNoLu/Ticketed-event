# File: backend/src/create_admin.py
import datetime
import traceback
from werkzeug.security import generate_password_hash
from app import create_app
from models import db, Admin

app = create_app()
with app.app_context():
    try:
        existing = Admin.query.filter_by(username='admin').first()
        if existing:
            print("Admin account already exists!")
        else:
            new_admin = Admin(
                id=30000001,
                name='Quản trị viên',
                email='admin@ticketweb.vn',
                phone_number='0999888777',
                username='admin',
                password=generate_password_hash('admin123'),
                avatar='https://ui-avatars.com/api/?name=Admin&background=00b14f&color=fff',
                dob=datetime.date(1990, 1, 1),
                access_level=1
            )
            db.session.add(new_admin)
            db.session.commit()
            print("------------------------------------------")
            print("ADMIN ACCOUNT CREATED SUCCESSFULLY!")
            print("Username: admin")
            print("Password: admin123")
            print("------------------------------------------")
    except Exception as e:
        db.session.rollback()
        print("An error occurred during admin creation:")
        print(str(e))
        traceback.print_exc()

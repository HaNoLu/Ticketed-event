from flask import Blueprint, render_template

# blueprint cho khách và trang chính
main_bp = Blueprint('public', __name__)

@main_bp.route('/')
def home():
    return render_template('landingpage.html')

@main_bp.route('/login')
def login():
    return render_template('login.html')

@main_bp.route('/register')
def register():
    return render_template('register.html')
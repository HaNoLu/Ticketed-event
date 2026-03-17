from flask import Blueprint, render_template

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/')
def admin_dashboard():
    return render_template('index_administrator.html')

@admin_bp.route('/login')
def login():
    return render_template('login.html')

@admin_bp.route('/register')
def register():
    return render_template('register.html')

# them route moi cho chuc nang quan ly nguoi dung
@admin_bp.route('/manage-users')
def manage_users():
    return render_template('manage_users.html')
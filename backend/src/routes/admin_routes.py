from flask import Blueprint, render_template

# khoi tao blueprint cho admin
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

@admin_bp.route('/manage-users')
def manage_users():
    return render_template('manage_users.html')
@admin_bp.route('/approve-events')
def approve_events():
    return render_template('approve_events.html')

@admin_bp.route('/revenue-report')
def revenue_report():
    return render_template('revenue_report.html')


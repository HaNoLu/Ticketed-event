from flask import Blueprint, render_template

# blueprint cho admin
admin_bp = Blueprint('admin', __name__)

# đổi route thành /admin
@admin_bp.route('/admin')
def admin_dashboard():
    return render_template('index_administrator.html')

@admin_bp.route('/manage-users')
def manage_users():
    return render_template('manage_users.html')

@admin_bp.route('/approve-events')
def approve_events():
    return render_template('approve_events.html')

@admin_bp.route('/revenue-report')
def revenue_report():
    return render_template('revenue_report.html')
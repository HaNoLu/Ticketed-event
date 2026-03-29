from flask import Blueprint, render_template, jsonify, request
from backend.src.services import event_service

# bp cho html
admin_bp = Blueprint('admin', __name__)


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



admin_api_bp = Blueprint('admin_api', __name__, url_prefix='/api/v1/admin')


@admin_api_bp.route('/events', methods=['GET'])
def get_admin_events():
    events, status_code = event_service.get_all_events_for_admin()
    return jsonify(events), status_code


@admin_api_bp.route('/events/<int:event_id>/status', methods=['PUT'])
def update_admin_event_status(event_id):
    data = request.get_json()
    action = data.get('action')
    if not action:
        return jsonify({"status": "error", "message": "Thiếu hành động!"}), 400

    result, status_code = event_service.update_event_status_by_id(event_id, action)
    return jsonify(result), status_code
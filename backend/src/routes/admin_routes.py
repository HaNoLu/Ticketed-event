import io
import pandas as pd
from datetime import datetime
from sqlalchemy import func
from flask_jwt_extended import jwt_required,get_jwt_identity
from flask import request, jsonify
from models import db,User,Customer,Organizer,Admin,Order,Event,OrderStatusEnum



from flask import Blueprint, render_template, jsonify, request,send_file
from services import event_service, user_service, admin_service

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


@admin_api_bp.route('/dashboard', methods=['GET'])
def get_dashboard_stats():
    res, code = admin_service.get_dashboard_stats()
    return jsonify(res), code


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


@admin_api_bp.route('/users', methods=['GET'])
def get_admin_users():
    result, status_code = user_service.get_all_users()
    return jsonify(result), status_code


@admin_api_bp.route('/users', methods=['POST'])
def create_admin_user():
    data = {
        'name': request.form.get('name'),
        'email': request.form.get('email'),
        'username': request.form.get('username'),
        'phone': request.form.get('phone'),
        'password': request.form.get('password'),
        'role': request.form.get('role'),
        'dob': request.form.get('dob')
    }

    avatar_file = request.files.get('avatar')

    if not all(data[k] for k in ("name", "email", "username", "password", "role", "dob")):
        return jsonify({"status": "error", "message": "Vui lòng điền đủ thông tin"}), 400

    result, status_code = user_service.add_new_user_by_admin(data, avatar_file)
    return jsonify(result), status_code


@admin_api_bp.route('/users/<int:user_id>/status', methods=['PUT'])
def toggle_user_status_api(user_id):
    result, status_code = user_service.toggle_user_status(user_id)
    return jsonify(result), status_code


@admin_api_bp.route('/users/<int:user_id>/role', methods=['PUT'])
def change_user_role_api(user_id):
    data = request.get_json()
    new_role = data.get('role')
    if not new_role:
        return jsonify({"status": "error", "message": "thiếu role mới"}), 400
    result, status_code = user_service.change_user_role(user_id, new_role)
    return jsonify(result), status_code


@admin_api_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_admin_user(user_id):
    result, status_code = user_service.delete_user(user_id)
    return jsonify(result), status_code


@admin_api_bp.route('/revenue', methods=['GET'])
def get_revenue_report_api():
    result, status_code = admin_service.get_revenue_report_data()
    return jsonify(result), status_code


@admin_api_bp.route('/events/<int:event_id>/payout', methods=['PUT'])
def payout_event_api(event_id):
    result, status_code = admin_service.process_event_payout(event_id)
    return jsonify(result), status_code


@admin_api_bp.route('/export/revenue', methods=['GET'])
def export_revenue_excel():
    # 1. Lấy event_id từ tham số URL truyền lên từ giao diện
    event_id = request.args.get('event_id')

    # 2. Xây dựng Query tính doanh thu
    query = db.session.query(
        Event.title,
        Organizer.company_name,
        func.count(Order.id).label('total_orders'),
        func.sum(Order.total_amount).label('total_revenue')
    ).join(Order, Event.id == Order.event_id) \
        .join(Organizer, Event.organizer_id == Organizer.id) \
        .filter(Order.status == OrderStatusEnum.PAID)

    # 3. NẾU CÓ CHỌN SỰ KIỆN -> Lọc chính xác theo Event ID
    if event_id and event_id.isdigit():
        query = query.filter(Event.id == int(event_id))

    revenue_data = query.group_by(Event.id).all()

    # 4. Xử lý Data xuất Excel
    data = []
    total_platform_fee = 0
    total_all_revenue = 0

    for row in revenue_data:
        event_title = row.title
        organizer = row.company_name
        total_orders = row.total_orders
        total_revenue = float(row.total_revenue)
        platform_fee = total_revenue * 0.10  # Lấy 10% phí

        total_all_revenue += total_revenue
        total_platform_fee += platform_fee

        data.append({
            "Tên Sự Kiện": event_title,
            "Ban Tổ Chức": organizer,
            "Số Đơn Thành Công": total_orders,
            "Tổng Tiền Bán Vé (VNĐ)": f"{total_revenue:,.0f}",
            "Phí Hệ Thống 10% (VNĐ)": f"{platform_fee:,.0f}",
            "Cần Thanh Toán Cho BTC (VNĐ)": f"{(total_revenue - platform_fee):,.0f}"
        })

    # Dòng trống
    data.append({"Tên Sự Kiện": "", "Ban Tổ Chức": "", "Số Đơn Thành Công": "", "Tổng Tiền Bán Vé (VNĐ)": "",
                 "Phí Hệ Thống 10% (VNĐ)": "", "Cần Thanh Toán Cho BTC (VNĐ)": ""})

    # Dòng Tổng Cộng
    data.append({
        "Tên Sự Kiện": "TỔNG CỘNG HỆ THỐNG",
        "Ban Tổ Chức": "",
        "Số Đơn Thành Công": "",
        "Tổng Tiền Bán Vé (VNĐ)": f"{total_all_revenue:,.0f}",
        "Phí Hệ Thống 10% (VNĐ)": f"{total_platform_fee:,.0f}",
        "Cần Thanh Toán Cho BTC (VNĐ)": f"{(total_all_revenue - total_platform_fee):,.0f}"
    })

    df = pd.DataFrame(data)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Bao_Cao_Doanh_Thu')
        worksheet = writer.sheets['Bao_Cao_Doanh_Thu']
        for column in worksheet.columns:
            worksheet.column_dimensions[column[0].column_letter].width = 28

    output.seek(0)
    filename = f"Revenue_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"

    return send_file(
        output,
        download_name=filename,
        as_attachment=True,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
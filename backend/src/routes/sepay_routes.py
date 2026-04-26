# File: backend/src/routes/sepay_routes.py
import os
import re
from flask import Blueprint, request, jsonify
from models import Order, OrderStatusEnum, Seat, SeatStatusEnum, db, User, Event

SEPAY_API_TOKEN = os.environ.get("SEPAY_API_TOKEN")
sepay_bp = Blueprint('sepay', __name__)


@sepay_bp.route('/api/webhook/sepay', methods=['POST'])
def sepay_webhook():
    token = os.environ.get("SEPAY_API_TOKEN", "hanolu")
    auth_header = request.headers.get('Authorization')
    
    if auth_header != f"Bearer {token}":
        print(f"DEBUG: Auth failed. Expected: Bearer {token}, Got: {auth_header}")
        return jsonify({"status": "error", "message": "Unauthorized"}), 401

    data = request.json
    transfer_content = data.get("content", "").upper()
    transfer_amount = int(data.get("transferAmount", 0))

    match = re.search(r'DH(\d+)', transfer_content)
    if not match:
        return jsonify({"message": "Không thấy mã đơn hàng hợp lệ"}), 200

    order_id = int(match.group(1))
    order = Order.query.get(order_id)

    if not order or order.status != OrderStatusEnum.PENDING:
        return jsonify({"message": "Đơn không hợp lệ hoặc đã xử lý"}), 200

    if transfer_amount < order.total_amount:
        return jsonify({"message": "Chuyển thiếu tiền, chờ xử lý thêm"}), 200

    try:
        order.status = OrderStatusEnum.PAID
        tickets_info = []

        for ticket in order.tickets:
            seat = Seat.query.get(ticket.seat_id)
            seat.status = SeatStatusEnum.SOLD
            seat.locked_until = None
            tickets_info.append({"seat_name": seat.seat_name, "ticket_code": ticket.ticket_code})

        db.session.commit()

        customer = User.query.get(order.customer_id)
        event = Event.query.get(order.event_id)
        try:
            from tasks import send_ticket_email_task
            send_ticket_email_task.delay(
                customer_email=customer.email, customer_name=customer.name,
                event_title=event.title, order_id=order.id, tickets=tickets_info
            )
        except Exception as e:
            print(f"Error queuing email task: {e}")
        return jsonify({"success": True, "message": "Thanh toán thành công"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
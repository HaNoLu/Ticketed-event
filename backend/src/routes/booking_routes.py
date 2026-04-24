# File: backend/src/routes/booking_routes.py
from flask import Blueprint, jsonify, request, session
from flask_jwt_extended import jwt_required, get_jwt_identity
from utils import BookingController
from models import Order, Seat

booking_bp = Blueprint('booking', __name__, url_prefix='/api/v1/bookings')


@booking_bp.route('', methods=['POST'])
@jwt_required()
def post_booking():
    try:
        identity = get_jwt_identity()
        user_id = int(identity)

        data = request.get_json() or {}
        event_id = data.get('event_id')
        seat_ids = data.get('seat_ids')

        booking, status = BookingController.create_booking(user_id, event_id, seat_ids)
        return jsonify(booking), status
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@booking_bp.route('/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order_detail(order_id):
    try:
        identity = get_jwt_identity()
        user_id = int(identity)
        response_data, status = BookingController.get_order_detail(user_id, order_id)
        return jsonify(response_data), status
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@booking_bp.route('/<int:order_id>/status', methods=['GET'])
@jwt_required()
def check_order_status(order_id):
    identity = get_jwt_identity()
    user_id = int(identity)
    order = Order.query.filter_by(id=order_id, customer_id=user_id).first()
    if not order:
        return jsonify({"status": "error", "message": "Không tìm thấy"}), 404

    tickets = []
    if order.status.name == 'PAID':
        for t in order.tickets:
            seat = Seat.query.get(t.seat_id)
            tickets.append({
                "seat_name": seat.seat_name if seat else "Unknown",
                "ticket_code": t.ticket_code
            })

    return jsonify({
        "status": "success",
        "data": {
            "status": order.status.name,
            "order_id": order.id,
            "total_amount": float(order.total_amount),
            "tickets": tickets
        }
    }), 200


@booking_bp.route('/<int:order_id>/payment', methods=['GET'])
@jwt_required()
def get_payment_info(order_id):
    try:
        identity = get_jwt_identity()
        user_id = int(identity)
        response_data, status = BookingController.get_payment_info(user_id, order_id)
        return jsonify(response_data), status
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
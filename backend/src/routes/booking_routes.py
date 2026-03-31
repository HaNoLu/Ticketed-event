from functools import wraps
from flask import Blueprint, jsonify, request, session

from backend.src.utils import BookingController

booking_bp = Blueprint('booking', __name__, url_prefix='/api/v1/bookings')


def login_required(f):


    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({"status": "error", "message": "Bạn chưa đăng nhập"}), 401
        return f(user_id, *args, **kwargs)

    return decorated_function


@booking_bp.route('/', methods=['POST'])
@login_required
def post_booking(user_id):
    try:
        data = request.get_json()
        event_id = data.get('event_id')
        seat_ids = data.get('seat_ids')

        booking, status = BookingController.create_booking(user_id, event_id, seat_ids)
        return jsonify(booking), status
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@booking_bp.route('/tickets', methods=['POST'])
@login_required
def create_ticket(user_id):
    try:
        data = request.get_json()
        order_id = data.get('order_id')
        seat_ids = data.get('seat_ids')

        result, status = BookingController.create_ticket(user_id, order_id, seat_ids)
        return jsonify(result), status
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@booking_bp.route('/orders/<int:order_id>', methods=['GET'])
@login_required
def get_order_detail(user_id, order_id):
    try:
        response_data, status = BookingController.get_order_detail(user_id, order_id)
        return jsonify(response_data), status
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

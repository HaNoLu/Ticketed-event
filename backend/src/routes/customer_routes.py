from functools import wraps

from flask import Blueprint, render_template, jsonify, session
from urllib3 import request
from utils import CustomerController

customer_bp = Blueprint('customer', __name__, url_prefix='/api/v1/customer')


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({"status": "error", "message": "Bạn chưa đăng nhập"}), 401
        return f(user_id, *args, **kwargs)

    return decorated_function

@customer_bp.route('/booking_history', methods=['GET'])
@login_required
def get_booking_history(user_id):
    booking_history, status = CustomerController.get_order_history(user_id)
    return jsonify(booking_history), status


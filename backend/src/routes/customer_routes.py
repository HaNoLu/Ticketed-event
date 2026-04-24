# File: backend/src/routes/customer_routes.py
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from utils import CustomerController

customer_bp = Blueprint('customer', __name__, url_prefix='/api/v1/customer')


@customer_bp.route('/booking_history', methods=['GET'])
@jwt_required()
def get_booking_history():
    try:
        identity = get_jwt_identity()
        user_id = int(identity)

        booking_history, status = CustomerController.get_order_history(user_id)
        return jsonify(booking_history), status

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
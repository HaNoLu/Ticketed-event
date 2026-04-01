from flask import Blueprint, request, jsonify
from services.auth_service import register_new_user,verify_login
from werkzeug.security import check_password_hash, generate_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
import datetime
api_auth_bp = Blueprint('api_auth', __name__, url_prefix='/api/v1/auth')

@api_auth_bp.route('/register', methods=['POST'])
def api_register():

    data = {
        'name': request.form.get('name'),
        'email': request.form.get('email'),
        'phone_number': request.form.get('phone_number'),
        'username': request.form.get('username'),
        'password': request.form.get('password'),
        'dob': request.form.get('dob'),
        'role': request.form.get('role', 'customer'), # 'customer' hoặc 'organizer'
        'company_name': request.form.get('company_name'),
        'bank_account': request.form.get('bank_account')
    }

    # Bắt buộc phải có email, pass, username...)
    if not data['email'] or not data['password'] or not data['username']:
        return jsonify({"status": "error", "message": "Vui lòng điền đủ các trường bắt buộc!"}), 400

    # 2. Hứng file ảnh (avatar)
    avatar_file = request.files.get('avatar')


    result, status_code = register_new_user(data, avatar_file)


    return jsonify(result), status_code

@api_auth_bp.route('/login', methods=['POST'])
def api_login():

    if request.is_json:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
    else:
        username = request.form.get('username')
        password = request.form.get('password')


    if not username or not password:
        return jsonify({"status": "error", "message": "Vui lòng nhập đủ Username và Password!"}), 400


    result, status_code = verify_login(username, password)

    return jsonify(result), status_code

@api_auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_my_profile():
    from models import User
    
    current_user_id = get_jwt_identity().get('id')
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({"status": "error", "message": "User not found"}), 404
        
    user_data = {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone_number": user.phone_number,
        "username": user.username,
        "avatar": user.avatar,
        "dob": user.dob.strftime('%Y-%m-%d') if user.dob else None,
        "type": user.type
    }
    
    # Get specific fields if any
    if user.type == 'customer':
        from models import Customer
        customer = Customer.query.get(user.id)
        if customer and customer.tier:
            user_data["tier"] = customer.tier.name
            
    elif user.type == 'organizer':
        from models import Organizer
        org = Organizer.query.get(user.id)
        if org:
            user_data["company_name"] = org.company_name
            user_data["bank_account"] = org.bank_account
            
    return jsonify({"status": "success", "user": user_data}), 200

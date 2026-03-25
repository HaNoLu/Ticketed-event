from flask import Blueprint, request, jsonify
from backend.src.services.auth_service import register_new_user

api_auth_bp = Blueprint('api_auth', __name__, url_prefix='/api/v1/auth')

@api_auth_bp.route('/register', methods=['POST'])
def api_register():
    # 1. form data, lấy data từ text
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

    # Validate cơ bản (Bắt buộc phải có email, pass, username...)
    if not data['email'] or not data['password'] or not data['username']:
        return jsonify({"status": "error", "message": "Vui lòng điền đủ các trường bắt buộc!"}), 400

    # 2. Hứng file ảnh (avatar)
    avatar_file = request.files.get('avatar')

    # 3. Giao cho tầng Service xử lý nghiệp vụ
    result, status_code = register_new_user(data, avatar_file)

    # 4. Trả kết quả JSON về cho Frontend
    return jsonify(result), status_code
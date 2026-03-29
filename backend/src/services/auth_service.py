import datetime

from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash, check_password_hash

from backend.src.models import db, Customer, Organizer,User
from backend.src.utils import upload_avatar_to_cloudinary


def register_new_user(data, avatar_file):
    from backend.src.models import User

    if User.query.filter_by(email=data['email']).first():
        return {"status": "error", "message": "Email đã được sử dụng!"}, 400

    if User.query.filter_by(username=data['username']).first():
        return {"status": "error", "message": "Username đã tồn tại!"}, 400

    # 2. Xử lý up ảnh lên Cloudinary (nếu có)
    avatar_url = "https://default-avatar.com/user.png"
    if avatar_file:
        avatar_url = upload_avatar_to_cloudinary(avatar_file)

    # 3. Mã hóa mật khẩu
    hashed_password = generate_password_hash(data['password'])

    # 4. Tự động sinh ID và Lưu
    try:

        prefix = 20000000 if data['role'] == 'organizer' else 10000000

        last_user = User.query.filter(User.id >= prefix, User.id < prefix + 10000000).order_by(User.id.desc()).first()

        new_id = (last_user.id + 1) if last_user else (prefix + 1)

        if data['role'] == 'organizer':
            new_user = Organizer(
                id=new_id,
                name=data['name'],
                email=data['email'],
                phone_number=data.get('phone_number', ''),
                username=data['username'],
                password=hashed_password,
                avatar=avatar_url,
                dob=datetime.datetime.strptime(data['dob'], '%Y-%m-%d'),
                company_name=data.get('company_name', ''),
                bank_account=data.get('bank_account', '')
            )
        else:
            # Mặc định là Customer
            new_user = Customer(
                id=new_id,
                name=data['name'],
                email=data['email'],
                phone_number=data.get('phone_number', ''),
                username=data['username'],
                password=hashed_password,
                avatar=avatar_url,
                dob=datetime.datetime.strptime(data['dob'], '%Y-%m-%d')
            )

        db.session.add(new_user)
        db.session.commit()
        return {"status": "success", "message": "Đăng ký tài khoản thành công!", "user_id": new_user.id}, 201

    except Exception as e:
        db.session.rollback()
        return {"status": "error", "message": f"Lỗi hệ thống: {str(e)}"}, 500


##-----login

def verify_login(username, password):
    from backend.src.models import User

    user = User.query.filter_by(username=username).first()

    if not user or not check_password_hash(user.password, password):
        return {"status": "error", "message": "Sai tên đăng nhập hoặc mật khẩu!"}, 401

    if not user.status:
        return {"status": "error", "message": "Tài khoản của bạn đã bị khóa!"}, 403

    user_identity = {
        "id": user.id,
        "username": user.username,
        "role": user.type,  # Cột 'type' chứa 'customer', 'organizer', hoặc 'admin'
        "name": user.name,
        "avatar": user.avatar
    }

    # hết tg tồn tại của token ->login lại
    access_token = create_access_token(identity=user_identity, expires_delta=datetime.timedelta(days=1))

    # 5. Trả về Token kèm thông tin user
    return {
        "status": "success",
        "message": "Đăng nhập thành công!",
        "access_token": access_token,
        "user": user_identity
    }, 200

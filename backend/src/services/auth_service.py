from backend.src.models import db, Customer, Organizer
from werkzeug.security import generate_password_hash
from backend.src.utils import upload_avatar_to_cloudinary
import datetime


def register_new_user(data, avatar_file):
    from backend.src.models import User

    # 1. Kiểm tra xem email hoặc username đã tồn tại chưa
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

    # 4. Tự động sinh ID và Lưu xuống Database
    try:
        # THUẬT TOÁN SINH ID 8 CHỮ SỐ Ở ĐÂY
        prefix = 20000000 if data['role'] == 'organizer' else 10000000

        # Quét xem trong MySQL, thằng user nào đang có ID lớn nhất trong phân khúc này
        last_user = User.query.filter(User.id >= prefix, User.id < prefix + 10000000).order_by(User.id.desc()).first()

        # Nếu đã có người, lấy ID đó + 1. Nếu chưa có ai, lấy 10000001 hoặc 20000001
        new_id = (last_user.id + 1) if last_user else (prefix + 1)

        if data['role'] == 'organizer':
            new_user = Organizer(
                id=new_id,  # ÉP CÁI ID TỰ CHẾ VÀO ĐÂY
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
                id=new_id,  # ÉP CÁI ID TỰ CHẾ VÀO ĐÂY LUÔN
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
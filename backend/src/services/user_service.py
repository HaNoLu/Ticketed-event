from models import db, User, Customer, Organizer, Admin
from werkzeug.security import generate_password_hash
from sqlalchemy import text
import datetime
from utils import upload_avatar_to_cloudinary


def get_all_users():
    try:
        users = User.query.order_by(User.id.desc()).all()
        user_list = []
        for u in users:
            user_list.append({
                "id": u.id,
                "id_str": f"#{u.id}",
                "name": u.name,
                "email": u.email,
                "phone_number": u.phone_number or "Chưa cập nhật",
                "username": u.username,
                "avatar": u.avatar if u.avatar else "https://ui-avatars.com/api/?name=" + u.name,
                "status": u.status,
                "role": u.type,
                "dob": u.dob.strftime("%d/%m/%Y") if u.dob else "Chưa cập nhật"
            })
        return {"status": "success", "data": user_list}, 200
    except Exception as e:
        return {"status": "error", "message": f"Lỗi hệ thống: {str(e)}"}, 500


def toggle_user_status(user_id):
    try:
        user = User.query.get(user_id)
        if not user:
            return {"status": "error", "message": "Không tìm thấy người dùng!"}, 404

        user.status = not user.status
        db.session.commit()

        action = "Mở khóa" if user.status else "Khóa"
        return {"status": "success", "message": f"Đã {action.lower()} tài khoản thành công!"}, 200
    except Exception as e:
        db.session.rollback()
        return {"status": "error", "message": f"Lỗi hệ thống: {str(e)}"}, 500


def change_user_role(user_id, new_role):
    try:
        user = User.query.get(user_id)
        if not user:
            return {"status": "error", "message": "Không tìm thấy người dùng!"}, 404

        old_role = user.type
        if old_role == new_role:
            return {"status": "error", "message": "Người dùng đã ở quyền này rồi!"}, 400

        db.session.execute(text(f"DELETE FROM {old_role} WHERE id = :id"), {"id": user_id})
        db.session.execute(text("UPDATE user SET type = :new_role WHERE id = :id"),
                           {"new_role": new_role, "id": user_id})

        if new_role == 'customer':
            db.session.execute(text("INSERT INTO customer (id, tier) VALUES (:id, 'MEMBER')"), {"id": user_id})
        elif new_role == 'organizer':
            db.session.execute(text("INSERT INTO organizer (id, company_name, bank_account) VALUES (:id, '', '')"),
                               {"id": user_id})
        elif new_role == 'admin':
            db.session.execute(text("INSERT INTO admin (id, access_level) VALUES (:id, 1)"), {"id": user_id})

        db.session.commit()
        return {"status": "success", "message": "Cập nhật quyền thành công!"}, 200
    except Exception as e:
        db.session.rollback()
        return {"status": "error", "message": f"Lỗi đổi quyền: {str(e)}"}, 500


def add_new_user_by_admin(data, avatar_file=None):
    try:
        if User.query.filter_by(email=data['email']).first():
            return {"status": "error", "message": "Email đã tồn tại!"}, 400
        if User.query.filter_by(username=data['username']).first():
            return {"status": "error", "message": "Username đã tồn tại!"}, 400

        role = data['role']
        prefix = 10000000
        if role == 'organizer':
            prefix = 20000000
        elif role == 'admin':
            prefix = 30000000

        last_user = User.query.filter(User.id >= prefix, User.id < prefix + 10000000).order_by(User.id.desc()).first()
        new_id = (last_user.id + 1) if last_user else (prefix + 1)

        hashed_password = generate_password_hash(data['password'])
        dob_obj = datetime.datetime.strptime(data['dob'], '%Y-%m-%d')

        if avatar_file:
            avatar_url = upload_avatar_to_cloudinary(avatar_file)
        else:
            avatar_url = f"https://ui-avatars.com/api/?name={data['name']}&background=random"

        if role == 'organizer':
            new_user = Organizer(id=new_id, name=data['name'], email=data['email'], phone_number=data['phone'],
                                 username=data['username'], password=hashed_password, dob=dob_obj, avatar=avatar_url,
                                 status=True)
        elif role == 'admin':
            new_user = Admin(id=new_id, name=data['name'], email=data['email'], phone_number=data['phone'],
                             username=data['username'], password=hashed_password, dob=dob_obj, avatar=avatar_url,
                             status=True)
        else:
            new_user = Customer(id=new_id, name=data['name'], email=data['email'], phone_number=data['phone'],
                                username=data['username'], password=hashed_password, dob=dob_obj, avatar=avatar_url,
                                status=True)

        db.session.add(new_user)
        db.session.commit()
        return {"status": "success", "message": "Thêm người dùng thành công!"}, 201
    except Exception as e:
        db.session.rollback()
        return {"status": "error", "message": f"Lỗi hệ thống: {str(e)}"}, 500


def delete_user(user_id):
    try:
        user = User.query.get(user_id)
        if not user:
            return {"status": "error", "message": "Không tìm thấy người dùng!"}, 404

        role = user.type
        db.session.execute(text(f"DELETE FROM {role} WHERE id = :id"), {"id": user_id})
        db.session.execute(text("DELETE FROM user WHERE id = :id"), {"id": user_id})

        db.session.commit()
        return {"status": "success", "message": "Xóa tài khoản thành công!"}, 200
    except Exception as e:
        db.session.rollback()
        if "foreign key constraint" in str(e).lower():
            return {"status": "error", "message": "Không thể xóa người dùng đã có giao dịch/sự kiện!"}, 400
        return {"status": "error", "message": f"Lỗi hệ thống: {str(e)}"}, 500
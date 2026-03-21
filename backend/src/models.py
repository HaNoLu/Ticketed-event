import enum
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, Integer, String, Boolean, DateTime, DECIMAL, ForeignKey, Enum as SAEnum, Date
from sqlalchemy.sql import func

app = Flask(__name__)
# Nhớ đổi mật khẩu và tên database cho khớp với máy ông nha
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:08032005@localhost/event'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==========================================
# 1. KHAI BÁO ENUM CHO CÁC TRẠNG THÁI & HẠNG
# ==========================================

class EventStatusEnum(enum.Enum):
    PENDING = 0    # Chờ Admin duyệt
    PUBLISHED = 1  # Đã đăng bán
    CANCELLED = 2  # Hủy bỏ

class SeatStatusEnum(enum.Enum):
    AVAILABLE = 0  # Trống
    LOCKED = 1     # Đang giữ chỗ
    SOLD = 2       # Đã bán

class OrderStatusEnum(enum.Enum):
    PENDING = 0    # Đang chờ thanh toán
    PAID = 1       # Đã thanh toán
    FAILED = 2     # Thất bại/Hết hạn

class CustomerTierEnum(enum.Enum):
    MEMBER = 0     # Thành viên mới
    VIP = 1        # Khách quen
    VVIP = 2       # Khách sộp


# ==========================================
# 2. CẤP ĐỘ 1: LỚP BASE USER
# ==========================================

class User(db.Model):
    __tablename__ = 'user'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(250), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    phone_number = Column(String(15), unique=True)
    username = Column(String(50), nullable=False, unique=True)
    password = Column(String(255), nullable=False)
    status = Column(Boolean, default=True)  # True: Active, False: Inactive
    avatar = Column(String(500), default="https://default-avatar.com/user.png") # Cột avatar ông đã có sẵn nè
    dob = Column(Date, nullable=False)
    type = Column(String(50)) # Cột phân loại Kế thừa

    __mapper_args__ = {
        'polymorphic_identity': 'user',
        'polymorphic_on': type
    }


# ==========================================
# 3. CẤP ĐỘ 2: CÁC ACTOR KẾ THỪA TỪ USER
# ==========================================

class Customer(User):
    __tablename__ = 'customer'
    id = Column(Integer, ForeignKey('user.id'), primary_key=True)

    tier = Column(SAEnum(CustomerTierEnum), default=CustomerTierEnum.MEMBER)

    __mapper_args__ = {
        'polymorphic_identity': 'customer'
    }

    orders = db.relationship('Order', backref='customer', lazy=True)

class Organizer(User):
    __tablename__ = 'organizer'
    id = Column(Integer, ForeignKey('user.id'), primary_key=True)

    company_name = Column(String(250))
    bank_account = Column(String(100))

    __mapper_args__ = {
        'polymorphic_identity': 'organizer'
    }

    events = db.relationship('Event', backref='organizer', lazy=True)

class Admin(User):
    __tablename__ = 'admin'
    id = Column(Integer, ForeignKey('user.id'), primary_key=True)

    access_level = Column(Integer, default=1)

    __mapper_args__ = {
        'polymorphic_identity': 'admin'
    }


# ==========================================
# 4. CÁC BẢNG NGHIỆP VỤ (Sự kiện, Vé, Đơn hàng)
# ==========================================

class Event(db.Model):
    __tablename__ = 'events'
    id = Column(Integer, primary_key=True, autoincrement=True)
    organizer_id = Column(Integer, ForeignKey('organizer.id'), nullable=False)
    title = Column(String(200), nullable=False)
    thumbnail = Column(String(500), nullable=True)
    description = Column(db.Text, nullable=True)
    location = Column(String(255), nullable=False)
    start_time = Column(DateTime, nullable=False)

    status = Column(SAEnum(EventStatusEnum), default=EventStatusEnum.PENDING)

    ticket_types = db.relationship('TicketType', backref='event', lazy=True)
    seats = db.relationship('Seat', backref='event', lazy=True)

class TicketType(db.Model):
    __tablename__ = 'ticket_types'
    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(Integer, ForeignKey('events.id'), nullable=False)
    name = Column(String(50), nullable=False)
    price = Column(DECIMAL(10, 2), nullable=False)
    total_quantity = Column(Integer, nullable=False)

    __table_args__ = (
        db.CheckConstraint('price >= 0', name='check_price_positive'),
        db.CheckConstraint('total_quantity >= 0', name='check_quantity_positive'),
    )

class Seat(db.Model):
    __tablename__ = 'seats'
    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(Integer, ForeignKey('events.id'), nullable=False)
    ticket_type_id = Column(Integer, ForeignKey('ticket_types.id'), nullable=False)
    seat_name = Column(String(10), nullable=False)

    status = Column(SAEnum(SeatStatusEnum), default=SeatStatusEnum.AVAILABLE)
    locked_until = Column(DateTime, nullable=True)

    __table_args__ = (db.UniqueConstraint('event_id', 'seat_name', name='_event_seat_uc'),)

class Order(db.Model):
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer, ForeignKey('customer.id'), nullable=False)
    event_id = Column(Integer, ForeignKey('events.id'), nullable=False)
    total_amount = Column(DECIMAL(10, 2), nullable=False)

    status = Column(SAEnum(OrderStatusEnum), default=OrderStatusEnum.PENDING)

    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    tickets = db.relationship('Ticket', backref='order', lazy=True)

class Ticket(db.Model):
    __tablename__ = 'tickets'
    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    seat_id = Column(Integer, ForeignKey('seats.id'), nullable=False, unique=True)
    ticket_code = Column(String(100), nullable=False, unique=True)
    is_checked_in = Column(Boolean, default=False)

if __name__ == '__main__':
    with app.app_context():
        # Xóa bảng cũ và tạo lại bảng mới
        db.drop_all()
        db.create_all()
        print("Đã tạo Database thành công!")
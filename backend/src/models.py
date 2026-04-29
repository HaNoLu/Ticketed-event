import enum
import sys
import os
from sqlalchemy import Column, Integer, String, Boolean, DateTime, DECIMAL, ForeignKey, Enum as SAEnum, Date
from sqlalchemy.sql import func
from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()
class EventStatusEnum(enum.Enum):
    PENDING = 0
    PUBLISHED = 1
    CANCELLED = 2
class EventCategoryEnum(enum.Enum):
    MUSIC = 0
    WORKSHOP = 1
    ENTERTAINMENT = 2
class SeatStatusEnum(enum.Enum):
    AVAILABLE = 0
    LOCKED = 1
    SOLD = 2
class OrderStatusEnum(enum.Enum):
    PENDING = 0
    PAID = 1
    FAILED = 2
class CustomerTierEnum(enum.Enum):
    MEMBER = 0
    VIP = 1
    VVIP = 2
class User(db.Model):
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(250), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    phone_number = Column(String(15), unique=True)
    username = Column(String(50), nullable=False, unique=True)
    password = Column(String(255), nullable=False)
    status = Column(Boolean, default=True)
    avatar = Column(String(500), default="https://default-avatar.com/user.png")
    dob = Column(Date, nullable=False)
    type = Column(String(50))
    __mapper_args__ = {
        'polymorphic_identity': 'user',
        'polymorphic_on': type
    }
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
class Event(db.Model):
    __tablename__ = 'events'
    id = Column(Integer, primary_key=True, autoincrement=True)
    organizer_id = Column(Integer, ForeignKey('organizer.id'), nullable=False)
    title = Column(String(200), nullable=False)
    thumbnail = Column(String(500))
    description = db.Column(db.Text)
    location = Column(String(255), nullable=False)
    start_time = Column(DateTime, nullable=False)
    category = Column(SAEnum(EventCategoryEnum), default=EventCategoryEnum.MUSIC)
    status = Column(SAEnum(EventStatusEnum), default=EventStatusEnum.PENDING)
    is_payout_completed = Column(Boolean, default=False)
    ticket_types = db.relationship('TicketType', backref='event', lazy=True)
    seats = db.relationship('Seat', backref='event', lazy=True)
class TicketType(db.Model):
    __tablename__ = 'ticket_types'
    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey('events.id'), nullable=False)
    name = Column(String(50), nullable=False)
    price = Column(DECIMAL(10, 2), nullable=False)
    total_quantity = Column(Integer, nullable=False)
    __table_args__ = (
        db.CheckConstraint('price >= 0'),
        db.CheckConstraint('total_quantity >= 0'),
    )
class Seat(db.Model):
    __tablename__ = 'seats'
    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey('events.id'), nullable=False)
    ticket_type_id = Column(Integer, ForeignKey('ticket_types.id'), nullable=False)
    seat_name = Column(String(10), nullable=False)
    status = Column(SAEnum(SeatStatusEnum), default=SeatStatusEnum.AVAILABLE)
    locked_until = Column(DateTime)
    ticket_type = db.relationship('TicketType', backref='seats', lazy=True)
    __table_args__ = (
        db.UniqueConstraint('event_id', 'seat_name'),
    )
class Order(db.Model):
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customer.id'), nullable=False)
    event_id = Column(Integer, ForeignKey('events.id'), nullable=False)
    total_amount = Column(DECIMAL(10, 2), nullable=False)
    status = Column(SAEnum(OrderStatusEnum), default=OrderStatusEnum.PENDING)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    tickets = db.relationship('Ticket', backref='order', lazy=True)
    event = db.relationship('Event', backref='orders', lazy=True)
class Ticket(db.Model):
    __tablename__ = 'tickets'
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    seat_id = Column(Integer, ForeignKey('seats.id'), nullable=False, unique=True)
    ticket_code = Column(String(100), nullable=False, unique=True)
    is_checked_in = Column(Boolean, default=False)
    seat = db.relationship('Seat', backref='tickets', lazy=True)
def create_db():
    sys.modules['models'] = sys.modules[__name__]
    from __init__ import create_app
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()
        print("Database structure created successfully!")
        init_sql_path = os.path.join(os.path.dirname(__file__), '../database/migrations/init.sql')
        if not os.path.exists(init_sql_path):
             init_sql_path = '/app/database/migrations/init.sql'
        if os.path.exists(init_sql_path):
            print(f"Loading data from {init_sql_path}...")
            try:
                with open(init_sql_path, 'r', encoding='utf-8') as f:
                    sql_content = f.read()
                from sqlalchemy import text
                for statement in sql_content.split(';'):
                    if statement.strip():
                        db.session.execute(text(statement))
                db.session.commit()
                print("Data initialized successfully with UTF-8 encoding!")
            except Exception as e:
                db.session.rollback()
                print(f"Error loading init.sql: {e}")
        else:
            print(f"Warning: init.sql not found at {init_sql_path}")
if __name__ == "__main__":
    create_db()
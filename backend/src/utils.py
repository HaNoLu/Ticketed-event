import random
import string

import cloudinary
import cloudinary.uploader
import cloudinary.api
from sqlalchemy.orm import joinedload

#from backend.src.rabbitmq import publish_email_job

cloudinary.config(
    cloud_name="dmhnfoc9i",
    api_key="968937366668172",
    api_secret="njWCbL0HBD6EV7Az_GKeVMCIM9c"
)


def upload_avatar_to_cloudinary(file):
    try:
        # Upload lên folder 'tickethub_avatars' trên cloudinary
        upload_result = cloudinary.uploader.upload(file, folder="tickethub_avatars")
        return upload_result.get("secure_url")  # Trả về cái link ảnh https://...
    except Exception as e:
        print("Lỗi up ảnh:", e)
        return "https://default-avatar.com/user.png"  # Lỗi thì cho xài avatar mặc định


from models import db, Event, TicketType, Seat, Ticket, Order, EventStatusEnum, SeatStatusEnum, OrderStatusEnum, User, Customer
from datetime import datetime, timedelta


class BookingController:
    @staticmethod
    def _ensure_customer(user_id):
        customer = Customer.query.get(user_id)
        if not customer:
            return None, ({"status": "error", "message": "Tài khoản hiện tại không phải customer hợp lệ hoặc chưa tồn tại trong bảng customer"}, 400)
        return customer, None

    def _generate_unique_ticket_code(event_id, seat_name):
        # Lặp đến khi ra mã chưa tồn tại trong DB
        while True:
            suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
            code = f"TK-{event_id}-{seat_name}-{suffix}"
            existed = Ticket.query.filter_by(ticket_code=code).first()
            if not existed:
                return code

    @staticmethod
    def get_ticket_code(event_id, seat_id):
        try:
            ticket = Ticket.query.filter_by(seat_id=seat_id).first()
            if not ticket:
                return {"status": "error", "message": "Vé không tồn tại"}, 400
            return {"status": "success", "data": {"ticket_code": ticket.ticket_code}}, 200
        except Exception as e:
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def get_order_detail(user_id, order_id):
        try:
            order = Order.query.filter_by(id=order_id, customer_id=user_id).first()
            if not order:
                return {"stauts": "error", "message": "Đơn hàng không tồn tại"}, 400
            data = {
                "order_id": order.id,
                "customer_id": order.customer_id,
                "total_amount": float(order.total_amount),
                "status": order.status.name,
                "created_at": order.created_at.isoformat(),
                "seats": [],
            }
            ticket_list = order.tickets
            seat_ids = [t.seat_id for t in ticket_list]

            seats = Seat.query.filter(Seat.id.in_(seat_ids)).all()
            seat_map = {s.id: s for s in seats}

            ticket_type_ids = [s.ticket_type_id for s in seats]
            ticket_type_map = {tt.id: tt for tt in ticket_type_ids}
            for t in ticket_list:
                s = seat_map.get[t.seat_id]
                tt = ticket_type_map.get(s.ticket_type_id)
                data["seats"].append({
                    "seat_id": s.id,
                    "seat_name": s.seat_name,
                    "ticket_type_name": tt.name,
                    "price": float(tt.price),
                    "ticket_id": t.id
                })

            return {"status": "success", "data": data}, 200
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @staticmethod
    def pay_booking(user_id, seat_ids, order_id):
        try:
            if not seat_ids or not isinstance(seat_ids, list):
                return {"status": "error", "message": "Danh sách ghế không hợp lệ"}, 400

            order = Order.query.filter_by(id=order_id, customer_id=user_id).first()

            if not order:
                return {"status": "error", "message": "Không tìm thấy đơn hàng"}, 404

            if order.status == OrderStatusEnum.PAID:
                return {"status": "error", "message": "Đơn hàng đã được thanh toán"}, 400
            if order.status == OrderStatusEnum.FAILED:
                return {"status": "error", "message": "Đơn hàng đã hết hạn hoặc thanh toán thất bại"}, 400

            seats = Seat.query.filter(Seat.id.in_(seat_ids)).with_for_update().all()

            if len(seats) != len(seat_ids):
                return {"status": "error", "message": "Dữ liệu ghế không khớp"}, 400

            now = datetime.now()

            for seat in seats:
                if seat.status != SeatStatusEnum.LOCKED:
                    db.session.rollback()
                    return {
                        "status": "error",
                        "message": f"Ghế {seat.seat_name} không còn được giữ chỗ (không ở trạng thái LOCKED)."
                    }, 400

                if seat.locked_until is None or seat.locked_until < now:
                    db.session.rollback()
                    return {
                        "status": "error",
                        "message": f"Ghế {seat.seat_name} đã hết thời gian giữ chỗ. Vui lòng đặt lại!"
                    }, 400

            order.status = OrderStatusEnum.PAID
            order.updated_at = datetime.utcnow()

            tickets = []
            for seat in seats:
                seat.status = SeatStatusEnum.SOLD
                seat.locked_until = None

                ticket_code = BookingController._generate_unique_ticket_code(order.event_id, seat.seat_name)

                new_ticket = Ticket(
                    order_id=order.id,
                    seat_id=seat.id,
                    ticket_code=ticket_code,
                    is_checked_in=False
                )
                db.session.add(new_ticket)

                tickets.append({
                    "seat_id": seat.id,
                    "seat_name": seat.seat_name,
                    "ticket_code": ticket_code
                })

            db.session.commit()
            customer = User.query.get(user_id)
            event = Event.query.get(order.event_id)

            data = {
                "order_id": order.id,
                "total_amount": float(order.total_amount),
                "order_status": order.status.name,
                "tickets": tickets,
            }
            return {"status": "success", "data": data}, 200

        except Exception as e:
            db.session.rollback()
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def create_booking(user_id, event_id, seat_ids):
        try:
            customer, error = BookingController._ensure_customer(user_id)
            if error:
                return error

            if not seat_ids or not isinstance(seat_ids, list):
                return {"status": "error", "message": "Danh sách ghế không hợp lệ"}, 400

            if not event_id:
                return {"status": "error", "message": "Thiếu ID sự kiện"}, 400

            seats = Seat.query.filter(Seat.event_id == event_id, Seat.id.in_(seat_ids)).with_for_update().all()

            if len(seats) != len(seat_ids):
                db.session.rollback()
                return {"status": "error", "message": "Ghế không tồn tại"}, 400

            now = datetime.now()
            for seat in seats:
                if seat.status == SeatStatusEnum.SOLD:
                    return {"status": "error", "message": "Ghế đã được bán"}, 400
                if seat.status == SeatStatusEnum.LOCKED and (seat.locked_until and seat.locked_until > now):
                    return {"status": "error", "message": "Ghế đã có người đặt"}, 400

            ticket_type_ids = list({s.ticket_type_id for s in seats})
            ticket_types = TicketType.query.filter(TicketType.id.in_(ticket_type_ids)).all()
            tt_map = {tt.id: tt for tt in ticket_types}

            lock_time = now + timedelta(minutes=5)
            total_amount = 0
            seat_data = []
            for seat in seats:
                tt = tt_map.get(seat.ticket_type_id)
                total_amount += float(tt.price)

                seat.locked_until = lock_time
                seat.status = SeatStatusEnum.LOCKED

                seat_data.append({
                    "seat_id": seat.id,
                    "seat_name": seat.seat_name,
                    "price": float(tt.price)
                })

            new_order = Order(
                event_id=event_id,
                customer_id=customer.id,
                total_amount=total_amount,
                status=OrderStatusEnum.PENDING
            )

            db.session.add(new_order)
            db.session.commit()

            data = {
                "order_id": new_order.id,
                "event_id": event_id,
                "order_status": new_order.status.name,
                "total_amount": total_amount,
                "seats": seat_data,
            }

            return {"status": "success", "data": data}, 201

        except Exception as e:
            db.session.rollback()
            return {"status": "error", "message": str(e)}, 500


class CustomerController:

    @staticmethod
    def get_order_history(user_id):
        try:
            orders = Order.query.options(
                joinedload(Order.event),
                joinedload(Order.tickets).
                joinedload(Ticket.seat).
                joinedload(Seat.ticket_type)
            ).filter(Order.customer_id == user_id
                     ).order_by(Order.created_at.desc()).all()

            if not orders:
                return {"status": "success", "message": "Chưa có đơn hàng nào", "data": []}, 200

            booking_history = []
            for order in orders:
                order_data = {
                    "order_id": order.id,
                    "status": order.status.name,
                    "event": {
                        "event_id": order.event.id,
                        "title": order.event.title,
                        "location": order.event.location,
                        "category": order.event.category
                    },
                    "tickets": []
                }

                for ticket in order.tickets:
                    order_data["tickets"].append({
                        "ticket_id": ticket.id,
                        "ticket_type": ticket.seat.ticket_type.name,
                        "ticket_code": ticket.ticket_code,
                    })
                booking_history.append(order_data)

            return {"status": "success", "data": booking_history}, 200

        except Exception as e:
            return {"status": "error", "message": str(e)}, 500


class EventController:
    @staticmethod
    def get_seats(event_id):
        event = Event.query.filter_by(id=event_id).first()

        if not event:
            return {"status": "error", "message": "Sự kiện không tồn tại"}, 404

        ticket_types = TicketType.query.filter_by(event_id=event_id).all()
        ticket_type_map = {tt.id: tt for tt in ticket_types}
        seat_list = []

        for seat in event.seats:
            if (seat.locked_until and seat.locked_until < datetime.now()):
                seat.status = SeatStatusEnum.AVAILABLE
                seat.locked_until = None
                db.session.commit()
            tt = ticket_type_map.get(seat.ticket_type_id)
            seat_list.append({
                "seat_id": seat.id,
                "seat_name": seat.seat_name,
                "seat_status": seat.status.name,
                "price": float(tt.price),
                "ticket_type_name": tt.name,
            })

        data = {
            "event_id": event.id,
            "seats": seat_list,
        }
        return {"status": "success", "data": data}, 200

    @staticmethod
    def get_featured_events(limit):
        try:
            query = Event.query.filter(Event.status == EventStatusEnum.PUBLISHED).order_by(Event.start_time.asc())
            events = query.limit(limit).all()
            if not events:
                return {"status": "success", "message": "Không tìm thấy sự kiện", "data": []}, 200
            events_data = []
            for event in events:
                min_price = 0
                if event.ticket_types:
                    min_price = min([float(tt.price) for tt in event.ticket_types])

                events_data.append({
                    "id": event.id,
                    "title": event.title,
                    "thumbnail": event.thumbnail,
                    "location": event.location,
                    "start_time": event.start_time.isoformat() if event.start_time else None,
                    "min_price": min_price,
                    "category": event.category.name if hasattr(event, 'category') and event.category else 'MUSIC'
                })
            return {"status": "success", "data": events_data}, 200

        except Exception as e:
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def search_events(keyword=None, date=None):
        try:
            query = Event.query.filter_by(status=EventStatusEnum.PUBLISHED)
            if keyword:
                query = query.filter(Event.title.ilike(f"%{keyword}%"))

            if date:
                try:
                    target_date = datetime.strptime(date, "%d-%m-%Y").date()
                    query = query.filter(db.func.date(Event.start_time) == target_date)
                except ValueError:
                    return {"status": "error", "message": "Ngày không hợp lệ, định dạng phải là DD-MM-YYYY"}, 400

            result = []
            for event in query:
                result.append({
                    "id": event.id,
                    "title": event.title,
                    "thumbnail": event.thumbnail,
                    "location": event.location,
                    "category": event.category.name
                })

            return {"data": result}, 200
        except Exception as e:
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def get_event_by_id(event_id):
        try:
            event = Event.query.options(joinedload(Event.organizer), joinedload(Event.ticket_types)).filter(
                Event.id == event_id).first()
            if not event:
                return {"status": "error", "message": "Sự kiện không tồn tại"}, 404

            tickets = []
            for tt in event.ticket_types:
                tickets.append({
                    "id": tt.id,
                    "name": tt.name,
                    "price": float(tt.price),
                    "total_quantity": tt.total_quantity,
                })

            organizer = None
            if event.organizer:
                organizer = {
                    "id": event.organizer.id,
                    "company_name": event.organizer.company_name,
                    "email": event.organizer.email,
                }

            data = {
                "id": event.id,
                "title": event.title,
                "thumbnail": event.thumbnail,
                "description": event.description,
                "location": event.location,
                "start_time": event.start_time.isoformat(),
                "status": event.status.name,
                "category": event.category.name,
                "ticket_types": tickets,
                "organizer": organizer
            }

            return {"data": data}, 200
        except Exception as e:
            return {"status": "error", "message": str(e)}, 500


class OrganizerController:
    @staticmethod
    def _format_event_time(event_time):
        return event_time.strftime('%d/%m/%Y %H:%M') if event_time else None

    @staticmethod
    def _is_event_finished(event):
        return bool(event.start_time and event.start_time < datetime.now())

    @staticmethod
    def get_my_events(organizer_id):
        try:
            events = Event.query.filter(
                Event.organizer_id == organizer_id,
            ).all()
            result = []
            for event in events:
                finished = OrganizerController._is_event_finished(event)
                result.append({
                    "id": event.id,
                    "title": event.title,
                    "thumbnail": event.thumbnail,
                    "location": event.location,
                    "start_time": event.start_time.isoformat() if event.start_time else None,
                    "start_time_display": OrganizerController._format_event_time(event.start_time),
                    "status": event.status.name if hasattr(event, 'status') and event.status else None,
                    "display_status": "Đã kết thúc" if finished else (event.status.name if hasattr(event, 'status') and event.status else None),
                    "is_finished": finished,
                    "category": event.category.name if hasattr(event, 'category') and event.category else 'MUSIC'
                })
            return {"data": result}, 200
        except Exception as e:
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def create_event(organizer_id, data):
        try:
            # FIX: Tự động tạo một Organizer giả lập nếu chưa có trong DB để tránh lỗi Foreign Key
            from models import Organizer
            org = Organizer.query.get(organizer_id)
            if not org:
                # Cố gắng tạo một Organizer tạm thời
                try:
                    mock_org = Organizer(
                        id=organizer_id,
                        name="Trần Đức Luyến",
                        email="luyentd@ticket.com",
                        username="luyentd123",
                        password="123",
                        dob=datetime.now().date(),
                        company_name="Luyen Event Organization"
                    )
                    db.session.add(mock_org)
                    db.session.commit()
                except Exception as org_err:
                    db.session.rollback()
                    pass  # Bỏ qua nếu lỗi trùng email/username

            title = data.get('title')
            location = data.get('location')
            start_time_str = data.get('start_time')
            thumbnail = data.get('thumbnail')
            description = data.get('description')
            from models import EventCategoryEnum
            category_str = data.get('category', 'MUSIC').upper()
            try:
                category_enum = EventCategoryEnum[category_str]
            except KeyError:
                category_enum = EventCategoryEnum.MUSIC

            start_time = datetime.fromisoformat(start_time_str) if start_time_str else datetime.now()

            new_event = Event(
                organizer_id=organizer_id,
                title=title,
                location=location,
                start_time=start_time,
                thumbnail=thumbnail,
                description=description,
                category=category_enum,
                status=EventStatusEnum.PENDING
            )
            db.session.add(new_event)
            db.session.commit()
            return {"status": "success", "message": "Tạo sự kiện thành công", "event_id": new_event.id}, 201
        except Exception as e:
            db.session.rollback()
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def get_event_detail(event_id, organizer_id):
        try:
            event = Event.query.filter_by(id=event_id, organizer_id=organizer_id).first()
            if not event:
                return {"status": "error", "message": "Không tìm thấy sự kiện"}, 404

            ticket_types = []
            for tt in event.ticket_types:
                ticket_types.append({
                    "id": tt.id,
                    "name": tt.name,
                    "price": float(tt.price),
                    "total_quantity": tt.total_quantity
                })

            finished = OrganizerController._is_event_finished(event)

            data = {
                "id": event.id,
                "title": event.title,
                "thumbnail": event.thumbnail,
                "description": event.description,
                "location": event.location,
                "start_time": event.start_time.isoformat() if event.start_time else None,
                "start_time_display": OrganizerController._format_event_time(event.start_time),
                "status": event.status.name if hasattr(event, 'status') and event.status else None,
                "display_status": "Đã kết thúc" if finished else (event.status.name if hasattr(event, 'status') and event.status else None),
                "is_finished": finished,
                "category": event.category.name if hasattr(event, 'category') and event.category else 'MUSIC',
                "ticket_types": ticket_types
            }
            return {"data": data}, 200
        except Exception as e:
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def update_event(event_id, organizer_id, data):
        try:
            event = Event.query.filter_by(id=event_id, organizer_id=organizer_id).first()
            if not event:
                return {"status": "error", "message": "Không tìm thấy sự kiện"}, 404

            # Không cho phép cập nhật nếu sự kiện đã bị CANCELLED
            if event.status == EventStatusEnum.CANCELLED:
                return {"status": "error", "message": "Không thể cập nhật sự kiện đã hủy"}, 400

            if 'title' in data: event.title = data['title']
            if 'thumbnail' in data: event.thumbnail = data['thumbnail']
            if 'description' in data: event.description = data['description']
            if 'location' in data: event.location = data['location']
            if 'start_time' in data and data['start_time']:
                event.start_time = datetime.fromisoformat(data['start_time'])

            db.session.commit()
            return {"status": "success", "message": "Cập nhật sự kiện thành công"}, 200
        except Exception as e:
            db.session.rollback()
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def delete_event(event_id, organizer_id):
        try:
            event = Event.query.filter_by(id=event_id, organizer_id=organizer_id).first()
            if not event:
                return {"status": "error", "message": "Không tìm thấy sự kiện"}, 404

            # Kiểm tra xem đã có người mua vé chưa (thông qua bảng Order)
            has_orders = Order.query.filter_by(event_id=event.id).first()
            if has_orders:
                # Nếu đã có người mua vé, chỉ chuyển status thành CANCELLED thay vì xóa
                event.status = EventStatusEnum.CANCELLED
                db.session.commit()
                return {"status": "success", "message": "Sự kiện đã được hủy do đã có vé được bán ra"}, 200
            else:
                # Nếu chưa có vé nào bán, xóa Hard Delete các bảng liên quan rồi xóa sự kiện
                for seat in event.seats:
                    db.session.delete(seat)
                for tt in event.ticket_types:
                    db.session.delete(tt)
                db.session.delete(event)
                db.session.commit()
                return {"status": "success", "message": "Xóa sự kiện thành công"}, 200
        except Exception as e:
            db.session.rollback()
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def config_tickets(event_id, organizer_id, data):
        try:
            event = Event.query.filter_by(id=event_id, organizer_id=organizer_id).first()
            if not event:
                return {"status": "error", "message": "Không tìm thấy sự kiện hoặc bạn không có quyền"}, 404

            tickets = data.get('tickets', [])
            if not tickets:
                return {"status": "error", "message": "Dữ liệu vé không hợp lệ"}, 400

            for t in tickets:
                name = t.get('name')
                price = float(t.get('price', 0))
                quantity = int(t.get('quantity', 0))

                ticket_type = TicketType(
                    event_id=event.id,
                    name=name,
                    price=price,
                    total_quantity=quantity
                )
                db.session.add(ticket_type)
                db.session.flush()  # Để lấy ticket_type.id

                for i in range(1, quantity + 1):
                    seat = Seat(
                        event_id=event.id,
                        ticket_type_id=ticket_type.id,
                        seat_name=f"{name}-{i}",
                        status=SeatStatusEnum.AVAILABLE
                    )
                    db.session.add(seat)

            db.session.commit()
            return {"status": "success", "message": "Cấu hình vé thành công"}, 200
        except Exception as e:
            db.session.rollback()
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def reset_tickets(event_id, organizer_id):
        try:
            event = Event.query.filter_by(id=event_id, organizer_id=organizer_id).first()
            if not event:
                return {"status": "error", "message": "Không tìm thấy sự kiện"}, 404

            from models import Ticket, Seat, TicketType, Order
            seats = Seat.query.filter_by(event_id=event.id).all()
            seat_ids = [s.id for s in seats]
            if seat_ids:
                Ticket.query.filter(Ticket.seat_id.in_(seat_ids)).delete(synchronize_session=False)

            Seat.query.filter_by(event_id=event.id).delete()
            TicketType.query.filter_by(event_id=event_id).delete()

            db.session.commit()
            return {"status": "success", "message": "Đã xóa toàn bộ cấu hình vé và ghế"}, 200
        except Exception as e:
            db.session.rollback()
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def generate_default_layout(event_id, organizer_id):
        try:
            # First reset
            _, _ = OrganizerController.reset_tickets(event_id, organizer_id)

            # Row 1: Khách mời (20 vé) - Giá 0
            # Rows 2-3: VVIP (20 vé total -> 10 per row) - Giá 500k
            # Rows 4-6: VIP (30 vé total -> 10 per row) - Giá 300k
            # Rows 7-10: MEMBER (40 vé total -> 10 per row) - Giá 150k

            configs = [
                {"name": "KHÁCH MỜI", "price": 0, "rows": ["A"], "seats_per_row": 10},
                {"name": "VVIP", "price": 5000000, "rows": ["B", "C"], "seats_per_row": 10},
                {"name": "VIP", "price": 2500000, "rows": ["D", "E", "F"], "seats_per_row": 10},
                {"name": "MEMBER", "price": 1000000, "rows": ["G", "H", "I", "J"], "seats_per_row": 10},
            ]

            import random
            import string
            from models import Customer, Order, Ticket, OrderStatusEnum

            # Guest System customer
            guest_customer = Customer.query.filter_by(username="guest_system").first()
            if not guest_customer:
                from models import User
                # Cần ID không trùng lặp
                max_id = db.session.query(db.func.max(User.id)).scalar() or 0
                guest_customer = Customer(
                    id=max_id + 1,
                    name="Hệ Thống Khách Mời",
                    email=f"guest_{random.randint(100, 999)}@system.com",
                    username="guest_system",
                    password="system_password",
                    dob=datetime.now().date(),
                )
                db.session.add(guest_customer)
                db.session.flush()

            for config in configs:
                total_qty = len(config["rows"]) * config["seats_per_row"]
                tt = TicketType(
                    event_id=event_id,
                    name=config["name"],
                    price=config["price"],
                    total_quantity=total_qty
                )
                db.session.add(tt)
                db.session.flush()

                for row_label in config["rows"]:
                    for i in range(1, config["seats_per_row"] + 1):
                        seat_name = f"{row_label}{i}"
                        is_guest = (config["name"] == "KHÁCH MỜI")

                        seat = Seat(
                            event_id=event_id,
                            ticket_type_id=tt.id,
                            seat_name=seat_name,
                            status=SeatStatusEnum.SOLD if is_guest else SeatStatusEnum.AVAILABLE
                        )
                        db.session.add(seat)
                        db.session.flush()

                        if is_guest:
                            guest_order = Order.query.filter_by(customer_id=guest_customer.id, event_id=event_id,
                                                                status=OrderStatusEnum.PAID).first()
                            if not guest_order:
                                guest_order = Order(
                                    customer_id=guest_customer.id,
                                    event_id=event_id,
                                    total_amount=0,
                                    status=OrderStatusEnum.PAID
                                )
                                db.session.add(guest_order)
                                db.session.flush()

                            ticket_code = f"GUEST-{event_id}-{seat_name}"
                            ticket = Ticket(
                                order_id=guest_order.id,
                                seat_id=seat.id,
                                ticket_code=ticket_code,
                                is_checked_in=False
                            )
                            db.session.add(ticket)

            db.session.commit()
            return {"status": "success",
                    "message": "Đã tạo sơ đồ 110 ghế: Khách mời (20), VVIP (20), VIP (30), Member (40)."}, 200
        except Exception as e:
            db.session.rollback()
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def checkin_ticket(ticket_code, organizer_id):
        try:
            ticket = Ticket.query.filter_by(ticket_code=ticket_code).first()
            if not ticket:
                return {"status": "invalid", "message": "Vé giả hoặc không tồn tại"}, 404

            # Joins to check event organizer
            seat = Seat.query.get(ticket.seat_id)
            event = Event.query.get(seat.event_id)

            if event.organizer_id != organizer_id:
                return {"status": "invalid", "message": "Vé không thuộc sự kiện của bạn"}, 403

            if ticket.is_checked_in:
                return {"status": "invalid", "message": "Vé đã sử dụng"}, 400

            ticket.is_checked_in = True
            db.session.commit()
            return {"status": "valid", "message": "Vé hợp lệ, mời vào!"}, 200

        except Exception as e:
            db.session.rollback()
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def get_revenue(organizer_id):
        try:
            events = Event.query.filter_by(
                organizer_id=organizer_id,
                status=EventStatusEnum.PUBLISHED
            ).all()
            event_ids = [e.id for e in events]

            if not event_ids:
                return {"status": "success",
                        "data": {"total_revenue": 0, "tickets_sold": 0, "platform_fee": 0, "net_revenue": 0}}, 200

            orders = Order.query.filter(
                Order.event_id.in_(event_ids),
                Order.status == OrderStatusEnum.PAID
            ).all()

            total_revenue = sum(float(o.total_amount) for o in orders)

            paid_orders = [o for o in orders if float(o.total_amount) > 0]
            tickets_sold = Ticket.query.join(Order).filter(
                Order.id.in_([o.id for o in paid_orders])
            ).count()

            platform_fee = total_revenue * 0.1
            net_revenue = total_revenue - platform_fee

            data = {
                "total_revenue": total_revenue,
                "tickets_sold": tickets_sold,
                "platform_fee": platform_fee,
                "net_revenue": net_revenue,
                "revenue_by_event": []
            }

            # Update revenue by event
            for evt in events:
                evt_orders = [o for o in orders if o.event_id == evt.id]
                evt_revenue = sum(float(o.total_amount) for o in evt_orders)
                if evt_revenue > 0:
                    data["revenue_by_event"].append({
                        "event_name": evt.title,
                        "revenue": evt_revenue,
                        "net_revenue": evt_revenue * 0.9
                    })

            return {"status": "success", "data": data}, 200
        except Exception as e:
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def simulate_sales(event_id, organizer_id):
        try:
            event = Event.query.filter_by(id=event_id, organizer_id=organizer_id).first()
            if not event:
                return {"status": "error", "message": "Không tìm thấy sự kiện"}, 404

            from models import Customer, Order, Ticket, OrderStatusEnum, SeatStatusEnum
            import random
            import string

            # Guest System customer
            guest_customer = Customer.query.filter_by(username="guest_system").first()

            # Find all available seats
            available_seats = Seat.query.filter_by(event_id=event_id, status=SeatStatusEnum.AVAILABLE).all()
            if not available_seats:
                return {"status": "success", "message": "Không có thêm ghế trống để bán"}, 200

            # Calculate total amount
            total_rev = 0
            for seat in available_seats:
                tt = TicketType.query.get(seat.ticket_type_id)
                if tt:
                    total_rev += float(tt.price)

            # Create one order for all simulated sales
            order = Order(
                customer_id=guest_customer.id if guest_customer else 1,
                event_id=event_id,
                total_amount=total_rev,
                status=OrderStatusEnum.PAID
            )
            db.session.add(order)
            db.session.flush()

            for seat in available_seats:
                seat.status = SeatStatusEnum.SOLD
                ticket_code = f"TEST-{event_id}-{seat.seat_name}-" + ''.join(
                    random.choices(string.ascii_uppercase + string.digits, k=4))
                ticket = Ticket(
                    order_id=order.id,
                    seat_id=seat.id,
                    ticket_code=ticket_code,
                    is_checked_in=False
                )
                db.session.add(ticket)

            db.session.commit()
            return {"status": "success", "message": f"Đã 'bán sạch' {len(available_seats)} vé trống để bạn test!"}, 200
        except Exception as e:
            db.session.rollback()
            return {"status": "error", "message": str(e)}, 500

    @staticmethod
    def get_event_seats(event_id, organizer_id):
        try:
            event = Event.query.filter_by(id=event_id, organizer_id=organizer_id).first()
            if not event:
                return {"status": "error", "message": "Không tìm thấy sự kiện"}, 404

            from models import Ticket
            seats_data = []
            for seat in event.seats:
                ticket = Ticket.query.filter_by(seat_id=seat.id).first()
                seats_data.append({
                    "id": seat.id,
                    "seat_name": seat.seat_name,
                    "status": seat.status.name if seat.status else "AVAILABLE",
                    "ticket_type_id": seat.ticket_type_id,
                    "ticket_code": ticket.ticket_code if ticket else None,
                    "is_checked_in": ticket.is_checked_in if ticket else False
                })

            return {"status": "success", "seats": seats_data}, 200
        except Exception as e:
            return {"status": "error", "message": str(e)}, 500

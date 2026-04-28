# File: backend/src/tasks.py
import os
from celery import Celery
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from __init__ import create_app

flask_app = create_app()

RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'localhost')
celery_app = Celery(
    'ticket_tasks',
    broker=f'amqp://guest:guest@{RABBITMQ_HOST}:5672//'
)

SENDER_EMAIL = os.environ.get('MAIL_USERNAME')
SENDER_PASSWORD = os.environ.get('MAIL_PASSWORD')

from models import db, Order, SeatStatusEnum, OrderStatusEnum, Seat


@celery_app.task(name="cancel_expired_order_task")
def cancel_expired_order_task(order_id):
    with flask_app.app_context():
        try:
            order = Order.query.get(order_id)
            if not order:
                return f"Order {order_id} không tồn tại."

            if order.status == OrderStatusEnum.PENDING:
                order.status = OrderStatusEnum.FAILED
                # Nhả các ghế đang bị khóa
                for ticket in order.tickets:
                    seat = Seat.query.get(ticket.seat_id)
                    if seat and seat.status == SeatStatusEnum.LOCKED:
                        seat.status = SeatStatusEnum.AVAILABLE
                        seat.locked_until = None
                db.session.commit()
                return f"Đã tự động HỦY đơn hàng {order_id} và nhả ghế."

            return f"Đơn hàng {order_id} đã được thanh toán hoặc xử lý."
        except Exception as e:
            db.session.rollback()
            return f"Lỗi khi xử lý cancel_expired_order_task: {str(e)}"


@celery_app.task
def send_ticket_email_task(customer_email, customer_name, event_title, order_id, tickets):
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = customer_email
        msg['Subject'] = f"Xác nhận mua vé thành công - Order #{order_id}"

        lines = [
            f"Xin chào {customer_name},",
            "",
            f"Bạn đã thanh toán thành công cho sự kiện: {event_title}",
            f"Mã đơn hàng: {order_id}",
            "",
            "Danh sách vé:"
        ]
        for t in tickets:
            lines.append(f"- Ghế {t.get('seat_name')}: {t.get('ticket_code')}")
        lines.extend(["", "Cảm ơn bạn đã sử dụng TicketHub."])

        body = "\n".join(lines)
        msg.attach(MIMEText(body, 'plain', 'utf-8'))

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, customer_email, msg.as_string())
        server.quit()

        print(f"Đã gửi mail VÉ thành công tới {customer_email}")
        return True
    except Exception as e:
        print(f"Lỗi khi gửi mail VÉ: {str(e)}")
        return False


@celery_app.task
def send_approval_email_task(organizer_email, event_name, status):
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = organizer_email

        if status == 'approved':
            msg['Subject'] = f"SỰ KIỆN '{event_name}' ĐÃ ĐƯỢC DUYỆT"
            body = f"Chào Ban tổ chức,\n\nSự kiện '{event_name}' của bạn đã được Admin phê duyệt và chính thức mở bán trên TicketHub.\n\nChúc bạn bán được nhiều vé!\nĐội ngũ TicketHub."
        else:
            msg['Subject'] = f"Rất tiếc! Sự kiện '{event_name}' đã bị từ chối"
            body = f"Chào Ban tổ chức,\n\nSự kiện '{event_name}' của bạn chưa đáp ứng đủ tiêu chuẩn để phê duyệt. Vui lòng kiểm tra lại thông tin và thử lại.\n\nĐội ngũ TicketHub."

        msg.attach(MIMEText(body, 'plain', 'utf-8'))

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, organizer_email, text)
        server.quit()

        print(f"Đã gửi mail thành công tới {organizer_email}")
        return True
    except Exception as e:
        print(f"Lỗi khi gửi mail: {str(e)}")
        return False

#  cd backend/src  celery -A tasks.celery_app worker --loglevel=info --pool=solo
#MAIL_USERNAME=dephucau@gmail.com;MAIL_PASSWORD=afew famg pggg emzh
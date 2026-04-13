from celery import Celery
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

celery_app = Celery(
    'ticket_tasks',
    broker='amqp://guest:guest@localhost:5672//'
)

SENDER_EMAIL = "dephucau@gmail.com"
SENDER_PASSWORD = "afew famg pggg emzh"


@celery_app.task
def send_approval_email_task(organizer_email, event_name, status):

    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = organizer_email

        if status == 'approved':
            msg['Subject'] = f" Sự kiện '{event_name}' đã được duyệt"
            body = f"Chào Ban tổ chức,\n\nSự kiện '{event_name}' của bạn đã được Admin phê duyệt và chính thức mở bán trên TicketHub.\n\nChúc bạn bán được nhiều vé!\nĐội ngũ TicketHub."
        else:
            msg['Subject'] = f" Rất tiếc! Sự kiện '{event_name}' đã bị từ chối"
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
        print(f" Lỗi khi gửi mail: {str(e)}")
        return False

    #celery -A tasks.celery_app worker --loglevel=info --pool=solo
from models import db, Event, Organizer, EventStatusEnum
from sqlalchemy import case

from tasks import send_approval_email_task


def get_all_events_for_admin():
    try:
        pending_priority = case(
            (Event.status == EventStatusEnum.PENDING, 0),
            else_=1
        )

        events_data = db.session.query(Event, Organizer.company_name) \
            .join(Organizer, Event.organizer_id == Organizer.id) \
            .order_by(pending_priority, Event.id.desc()).all()

        event_list = []
        for event, company_name in events_data:
            event_list.append({
                "id": event.id,
                "id_str": f"#EV{event.id:03d}",
                "title": event.title,
                "thumbnail": event.thumbnail if event.thumbnail else "https://via.placeholder.com/400x300?text=No+Image",
                "location": event.location,
                "organizer_name": company_name or "Chưa cập nhật",
                "start_time": event.start_time.strftime("%d/%m/%Y"),
                "start_time_full": event.start_time.strftime("%d/%m/%Y %H:%M:%S"),
                "description": event.description or "Chưa có mô tả",
                "status_value": event.status.value  # 0: Pending, 1: Published, 2: Cancelled
            })

        return {"status": "success", "data": event_list}, 200

    except Exception as e:
        return {"status": "error", "message": str(e)}, 500


def update_event_status_by_id(event_id, action):
    try:
        event = Event.query.get(event_id)
        if not event:
            return {"status": "error", "message": "Không tìm thấy sự kiện"}, 404

        organizer_email = event.organizer.email if event.organizer else None

        if action == 'approve':
            event.status = EventStatusEnum.PUBLISHED
            message_success = "Đã DUYỆT sự kiện và gửi email thông báo!"

            if organizer_email:
                send_approval_email_task.delay(
                    organizer_email=organizer_email,
                    event_name=event.title,
                    status='approved'
                )

        elif action == 'reject':
            event.status = EventStatusEnum.CANCELLED
            message_success = "Đã TỪ CHỐI sự kiện và gửi email thông báo!"

            if organizer_email:
                send_approval_email_task.delay(
                    organizer_email=organizer_email,
                    event_name=event.title,
                    status='rejected'
                )
        else:
            return {"status": "error", "message": "Hành động không hợp lệ"}, 400

        db.session.commit()
        return {"status": "success", "message": message_success}, 200

    except Exception as e:
        db.session.rollback()
        return {"status": "error", "message": str(e)}, 500
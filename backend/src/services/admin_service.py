from models import db, Order, Event, User, Ticket, EventStatusEnum, OrderStatusEnum
from sqlalchemy.sql import func
from sqlalchemy import desc

def get_dashboard_stats():
    try:
        # 1. Total revenue
        total_revenue = db.session.query(func.sum(Order.total_amount)).filter(Order.status == OrderStatusEnum.PAID).scalar() or 0

        # 2. Pending events
        pending_events_count = Event.query.filter_by(status=EventStatusEnum.PENDING).count()

        # 3. Total users
        total_users = User.query.filter(User.type != 'admin').count()

        # 4. Tickets sold
        tickets_sold = Ticket.query.join(Order).filter(Order.status == OrderStatusEnum.PAID).count()

        # 5. Latest events
        latest_events = Event.query.options(db.joinedload(Event.organizer)).order_by(desc(Event.id)).limit(5).all()
        events_data = []
        for e in latest_events:
            events_data.append({
                "id": e.id,
                "title": e.title,
                "organizer_name": e.organizer.company_name if e.organizer else "Không xác định",
                "start_time": e.start_time.strftime("%d/%m/%Y"),
                "status": e.status.name
            })

        data = {
            "total_revenue": float(total_revenue),
            "pending_events": pending_events_count,
            "total_users": total_users,
            "tickets_sold": tickets_sold,
            "latest_events": events_data
        }

        return {"status": "success", "data": data}, 200

    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

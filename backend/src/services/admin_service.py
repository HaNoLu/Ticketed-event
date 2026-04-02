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


def get_revenue_report_data():
    try:

        total_rev = db.session.query(func.sum(Order.total_amount)).filter(
            Order.status == OrderStatusEnum.PAID).scalar() or 0
        total_rev = float(total_rev)

        tickets_sold = Ticket.query.join(Order).filter(Order.status == OrderStatusEnum.PAID).count()


        events = Event.query.all()
        event_details = []
        bar_labels = []
        bar_data = []

        for evt in events:
            # Đếm vé bán ra của sự kiện
            t_count = Ticket.query.join(Order).filter(Order.event_id == evt.id,
                                                      Order.status == OrderStatusEnum.PAID).count()

            # Tính doanh thu sự kiện
            e_rev = db.session.query(func.sum(Order.total_amount)).filter(Order.event_id == evt.id,
                                                                          Order.status == OrderStatusEnum.PAID).scalar() or 0
            e_rev = float(e_rev)

            if e_rev > 0:
                bar_labels.append(evt.title)
                bar_data.append(e_rev)

            org_name = evt.organizer.company_name if evt.organizer else "N/A"


            is_payout = getattr(evt, 'is_payout_completed', False)

            event_details.append({
                "event_id": evt.id,
                "title": evt.title,
                "organizer_name": org_name,
                "tickets_sold": t_count,
                "total_revenue": e_rev,
                "system_fee": e_rev * 0.1,
                "net_revenue": e_rev * 0.9,
                "is_payout_completed": is_payout
            })

        # Sắp xếp danh sách theo doanh thu giảm dần (chờ đối soát là ưu tiên cao nhất)
        def sort_priority(item):
            if not item['is_payout_completed'] and item['total_revenue'] > 0:
                priority = 0
            elif item['is_payout_completed'] and item['total_revenue'] > 0:
                priority = 1
            else:
                priority = 2

            # Trả về tuple (priority, -doanh thu)
            return (priority, -item['total_revenue'])

        event_details.sort(key=sort_priority)

        profit = total_rev * 0.1
        # Chỉ cộng dồn tiền chờ đối soát nếu is_payout_completed == False
        payout_pending = sum([e['net_revenue'] for e in event_details if not e['is_payout_completed']])

        data = {
            "summary": {
                "total_revenue": total_rev,
                "profit": profit,
                "payout_pending": payout_pending,
                "tickets_sold": tickets_sold
            },
            "charts": {
                "bar": {"labels": bar_labels, "data": bar_data},
                "pie": {"labels": ["Lợi nhuận (10%)", "Phải trả BTC (90%)"], "data": [profit, total_rev - profit]}
            },
            "details": event_details
        }
        return {"status": "success", "data": data}, 200

    except Exception as e:
        return {"status": "error", "message": str(e)}, 500


def process_event_payout(event_id):
    try:
        event = Event.query.get(event_id)
        if not event:
            return {"status": "error", "message": "Không tìm thấy sự kiện"}, 404

        event.is_payout_completed = True
        db.session.commit()
        return {"status": "success", "message": "Đã chốt đối soát thành công!"}, 200
    except Exception as e:
        db.session.rollback()
        return {"status": "error", "message": str(e)}, 500

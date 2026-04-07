from models import db, Order, Event, User, Ticket, TicketType, EventStatusEnum, OrderStatusEnum,Seat
from sqlalchemy.sql import func
from sqlalchemy import desc

def get_dashboard_stats():
    try:
        # Tổng doanh thu paid
        total_revenue = db.session.query(func.sum(Order.total_amount)).filter(
            Order.status == OrderStatusEnum.PAID).scalar() or 0
        total_revenue = float(total_revenue)

        # Tổng user không tính admin
        total_users = User.query.filter(User.type != 'admin').count()

        # Lấy sự kiện chờ duyệt
        pending_events_query = Event.query.filter_by(status=EventStatusEnum.PENDING).order_by(desc(Event.id))
        pending_events_count = pending_events_query.count()
        recent_pending = pending_events_query.limit(5).all()

        pending_events_list = []
        for e in recent_pending:
            pending_events_list.append({
                "id": e.id,
                "title": e.title,
                "organizer_name": e.organizer.company_name if e.organizer else "N/A",
                "start_time": e.start_time.strftime("%d/%m/%Y")
            })

        # Đối soát nợ
        unpaid_events = Event.query.filter_by(is_payout_completed=False).all()
        payout_pending = 0
        pending_payout_list = []

        for evt in unpaid_events:
            e_rev = db.session.query(func.sum(Order.total_amount)).filter(Order.event_id == evt.id,
                                                                          Order.status == OrderStatusEnum.PAID).scalar() or 0
            e_rev = float(e_rev)
            if e_rev > 0:
                net = e_rev * 0.9
                payout_pending += net
                pending_payout_list.append({
                    "id": evt.id,
                    "title": evt.title,
                    "organizer_name": evt.organizer.company_name if evt.organizer else "N/A",
                    "net_revenue": net
                })

        # Sắp xếp danh sách nợ từ cao xuống thấp
        pending_payout_list = sorted(pending_payout_list, key=lambda x: x['net_revenue'], reverse=True)[:5]

        data = {
            "total_revenue": total_revenue,
            "total_users": total_users,
            "pending_events_count": pending_events_count,
            "payout_pending": payout_pending,
            "pending_events_list": pending_events_list,
            "pending_payout_list": pending_payout_list
        }

        return {"status": "success", "data": data}, 200

    except Exception as e:
        return {"status": "error", "message": str(e)}, 500


def get_revenue_report_data():
    try:
        # Lấy tổng tiền
        total_rev = db.session.query(func.sum(Order.total_amount)).filter(
            Order.status == OrderStatusEnum.PAID).scalar() or 0
        total_rev = float(total_rev)

        # Truy vấn đếm vé chia loại (vé bth và guest)

        base_ticket_query = db.session.query(Ticket).join(Order).join(Seat).join(TicketType).filter(
            Order.status == OrderStatusEnum.PAID)

        paid_tickets_count = base_ticket_query.filter(TicketType.price > 0).count()
        guest_tickets_count = base_ticket_query.filter(TicketType.price == 0).count()
        total_tickets_count = paid_tickets_count + guest_tickets_count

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

        # Sắp xếp danh sách
        def sort_priority(item):
            if not item['is_payout_completed'] and item['total_revenue'] > 0:
                priority = 0
            elif item['is_payout_completed'] and item['total_revenue'] > 0:
                priority = 1
            else:
                priority = 2
            return (priority, -item['total_revenue'])

        event_details.sort(key=sort_priority)

        profit = total_rev * 0.1
        # Cộng dồn tiền đối soát
        payout_pending = sum([e['net_revenue'] for e in event_details if not e['is_payout_completed']])

        data = {
            "summary": {
                "total_revenue": total_rev,
                "profit": profit,
                "payout_pending": payout_pending,
                "total_tickets": total_tickets_count,
                "paid_tickets": paid_tickets_count,
                "guest_tickets": guest_tickets_count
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
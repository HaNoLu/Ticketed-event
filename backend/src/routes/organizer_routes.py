import os
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify, current_app
from werkzeug.utils import secure_filename
from utils import OrganizerController
organizer_bp = Blueprint('organizer', __name__)
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
        elif 'ticketHubToken' in request.cookies:
            token = request.cookies.get('ticketHubToken')
        if token:
            try:
                import jwt
                from flask import current_app
                secret_key = current_app.config.get('JWT_SECRET_KEY') or current_app.config.get('SECRET_KEY')
                decoded_token = jwt.decode(token, secret_key, algorithms=["HS256"], options={"verify_sub": False})
                raw_user_id = decoded_token.get('identity') or decoded_token.get('sub') or decoded_token.get('id')
                if isinstance(raw_user_id, dict):
                    user_id = raw_user_id.get('id') or raw_user_id.get('user_id')
                else:
                    user_id = raw_user_id
                if user_id:
                    session['user_id'] = int(user_id)
                    from models import User
                    user = User.query.get(session['user_id'])
                    if not user or user.type != 'organizer':
                        if request.is_json or request.path.startswith('/api/'):
                            return jsonify({"status": "error", "message": "Truy cập bị từ chối"}), 403
                        flash("Bạn không có quyền truy cập trang này", "danger")
                        return redirect('/')
                    return f(*args, **kwargs)
            except Exception as e:
                print(f"Lỗi giải mã Token: {str(e)}")
        if 'user_id' in session:
            from models import User
            user = User.query.get(session['user_id'])
            if not user or user.type != 'organizer':
                if request.is_json or request.path.startswith('/api/'):
                    return jsonify({"status": "error", "message": "Truy cập bị từ chối"}), 403
                flash("Bạn không có quyền truy cập trang này", "danger")
                return redirect('/')
            return f(*args, **kwargs)
        if request.is_json or request.path.startswith('/api/'):
            return jsonify({"status": "error", "message": "Vui lòng đăng nhập"}), 401
        return redirect('/login')
    return decorated_function
@organizer_bp.route('/organizer')
@login_required
def organizer_page():
    user_id = session.get('user_id')
    from models import Organizer
    organizer = Organizer.query.get(user_id)
    company_name = organizer.company_name if organizer else "Ban Tổ Chức"
    rev_res, _ = OrganizerController.get_revenue(user_id)
    evt_res, _ = OrganizerController.get_my_events(user_id)
    revenue_data = rev_res.get('data', {}) if rev_res.get('status') == 'success' else {}
    events_data = evt_res.get('data', [])
    events_data = events_data[:5]
    return render_template('organizer.html', active_nav='dashboard', revenue=revenue_data, events=events_data, company_name=company_name)
@organizer_bp.route('/organizer/events', methods=['GET'])
@login_required
def organizer_events():
    user_id = session.get('user_id')
    from models import Organizer
    organizer = Organizer.query.get(user_id)
    company_name = organizer.company_name if organizer else "Ban Tổ Chức"
    evt_res, status_code = OrganizerController.get_my_events(user_id)
    if request.is_json or request.path.startswith('/api/'):
        return jsonify(evt_res), status_code
    events_data = evt_res.get('data', []) if evt_res.get('status') != 'error' else []
    return render_template('organizer.html', page='event.html', active_nav='events', events=events_data, company_name=company_name)
@organizer_bp.route('/organizer/events/add', methods=['POST'])
@login_required
def add_event():
    user_id = session.get('user_id')
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    if 'thumbnail' in request.files:
        file = request.files['thumbnail']
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            upload_folder = os.path.join(current_app.static_folder, 'uploads')
            os.makedirs(upload_folder, exist_ok=True)
            file_path = os.path.join(upload_folder, filename)
            file.save(file_path)
            data['thumbnail'] = f'/uploads/{filename}'
    res, status_code = OrganizerController.create_event(user_id, data)
    if request.is_json or request.path.startswith('/api/'):
        return jsonify(res), status_code
    if res.get('status') == 'success':
        flash(res.get('message'), 'success')
    else:
        flash(res.get('message'), 'danger')
    return redirect(url_for('organizer.organizer_events'))
@organizer_bp.route('/organizer/events/delete/<int:event_id>', methods=['POST', 'DELETE'])
@login_required
def delete_event(event_id):
    user_id = session.get('user_id')
    res, status_code = OrganizerController.delete_event(event_id, user_id)
    if request.is_json or request.method == 'DELETE':
        return jsonify(res), status_code
    if res.get('status') == 'success':
        flash(res.get('message'), 'success')
    else:
        flash(res.get('message'), 'danger')
    return redirect(url_for('organizer.organizer_events'))
@organizer_bp.route('/organizer/events/edit/<int:event_id>', methods=['POST'])
@login_required
def edit_event(event_id):
    user_id = session.get('user_id')
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    if 'thumbnail' in request.files:
        file = request.files['thumbnail']
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            upload_folder = os.path.join(current_app.static_folder, 'uploads')
            os.makedirs(upload_folder, exist_ok=True)
            file_path = os.path.join(upload_folder, filename)
            file.save(file_path)
            data['thumbnail'] = f'/uploads/{filename}'
    res, status_code = OrganizerController.update_event(event_id, user_id, data)
    if request.is_json or request.path.startswith('/api/'):
        return jsonify(res), status_code
    if res.get('status') == 'success':
        flash(res.get('message'), 'success')
    else:
        flash(res.get('message'), 'danger')
    return redirect(url_for('organizer.organizer_events'))
@organizer_bp.route('/organizer/tickets', methods=['GET'])
@login_required
def organizer_tickets():
    user_id = session.get('user_id')
    from models import Organizer
    organizer = Organizer.query.get(user_id)
    company_name = organizer.company_name if organizer else "Ban Tổ Chức"
    event_id = request.args.get('event_id')
    event_detail = None
    events_list = []
    if event_id:
        res, _ = OrganizerController.get_event_detail(event_id, user_id)
        data = res.get('data')
        if data and data.get('status') == 'PUBLISHED':
            event_detail = data
        else:
            flash("Chỉ sự kiện đã PUBLISHED mới được vào xem vé!", "warning")
            return redirect(url_for('organizer.organizer_events'))
    else:
        res_events, _ = OrganizerController.get_my_events(user_id)
        all_events = res_events.get('data', [])
        events_list = [e for e in all_events if e.get('status') == 'PUBLISHED']
    return render_template('organizer.html', page='ticket_layout.html', active_nav='tickets', event=event_detail, events=events_list, company_name=company_name)
@organizer_bp.route('/api/v1/organizer/events/<int:event_id>/seats', methods=['GET'])
@login_required
def get_seats(event_id):
    user_id = session.get('user_id')
    res, status_code = OrganizerController.get_event_seats(event_id, user_id)
    return jsonify(res), status_code
@organizer_bp.route('/organizer/tickets/add', methods=['POST'])
@login_required
def add_ticket_config(event_id=None):
    user_id = session.get('user_id')
    if request.is_json:
        req_data = request.get_json()
        if not event_id:
            event_id = req_data.get('event_id')
        tickets_list = req_data.get('tickets', [])
    else:
        if not event_id:
            event_id = request.form.get('event_id')
        ticket_names = request.form.getlist('ticket_name[]')
        ticket_prices = request.form.getlist('ticket_price[]')
        ticket_quantities = request.form.getlist('ticket_quantity[]')
        tickets_list = []
        for i in range(len(ticket_names)):
            if ticket_names[i].strip():
                tickets_list.append({
                    'name': ticket_names[i],
                    'price': ticket_prices[i],
                    'quantity': ticket_quantities[i]
                })
    if not tickets_list:
        if request.is_json or request.path.startswith('/api/'):
            return jsonify({"status": "error", "message": "Vui lòng nhập ít nhất 1 hạng vé hợp lệ"}), 400
        flash("Vui lòng nhập ít nhất 1 hạng vé hợp lệ", "warning")
        return redirect(url_for('organizer.organizer_tickets', event_id=event_id))
    data = {'tickets': tickets_list}
    res, status_code = OrganizerController.config_tickets(event_id, user_id, data)
    if request.is_json or request.path.startswith('/api/'):
        return jsonify(res), status_code
    if res.get('status') == 'success':
        flash(res.get('message'), 'success')
    else:
        flash(res.get('message'), 'danger')
    return redirect(url_for('organizer.organizer_tickets', event_id=event_id))
@organizer_bp.route('/organizer/tickets/reset/<int:event_id>', methods=['POST'])
@login_required
def reset_tickets(event_id):
    user_id = session.get('user_id')
    res, status_code = OrganizerController.reset_tickets(event_id, user_id)
    if res.get('status') == 'success':
        flash(res.get('message'), 'success')
    else:
        flash(res.get('message'), 'danger')
    return redirect(url_for('organizer.organizer_tickets', event_id=event_id))
@organizer_bp.route('/organizer/tickets/generate_default/<int:event_id>', methods=['POST'])
@login_required
def generate_default_tickets(event_id):
    user_id = session.get('user_id')
    layout_type = request.form.get('layout_type', 'horizontal')
    res, status_code = OrganizerController.generate_default_layout(event_id, user_id, layout_type)
    if res.get('status') == 'success':
        flash(res.get('message'), 'success')
    else:
        flash(res.get('message'), 'danger')
    return redirect(url_for('organizer.organizer_tickets', event_id=event_id))
@organizer_bp.route('/organizer/tickets/simulate_sales/<int:event_id>', methods=['POST'])
@login_required
def simulate_sales(event_id):
    user_id = session.get('user_id')
    res, status_code = OrganizerController.simulate_sales(event_id, user_id)
    if res.get('status') == 'success':
        flash(res.get('message'), 'success')
    else:
        flash(res.get('message'), 'danger')
    return redirect(url_for('organizer.organizer_tickets', event_id=event_id))
@organizer_bp.route('/api/v1/organizer/checkin', methods=['POST'])
@organizer_bp.route('/organizer/checkin', methods=['GET', 'POST'])
@login_required
def organizer_checkin():
    user_id = session.get('user_id')
    from models import Organizer
    organizer = Organizer.query.get(user_id)
    company_name = organizer.company_name if organizer else "Ban Tổ Chức"
    checkin_res = None
    if request.method == 'POST':
        if request.is_json:
            ticket_code = request.get_json().get('ticket_code')
        else:
            ticket_code = request.form.get('ticket_code')
        if ticket_code:
            checkin_res, status_code = OrganizerController.checkin_ticket(ticket_code, user_id)
            if request.is_json or request.path.startswith('/api/'):
                return jsonify(checkin_res), status_code
    return render_template('organizer.html', page='checkin.html', active_nav='checkin', checkin_res=checkin_res, company_name=company_name)
@organizer_bp.route('/organizer/revenue')
@login_required
def organizer_revenue():
    user_id = session.get('user_id')
    from models import Organizer
    organizer = Organizer.query.get(user_id)
    company_name = organizer.company_name if organizer else "Ban Tổ Chức"
    rev_res, status_code = OrganizerController.get_revenue(user_id)
    if request.is_json or request.path.startswith('/api/'):
        return jsonify(rev_res), status_code
    revenue_data = rev_res.get('data', {}) if rev_res.get('status') == 'success' else {}
    return render_template('organizer.html', page='organizer_revenue.html', active_nav='revenue', revenue=revenue_data, company_name=company_name)
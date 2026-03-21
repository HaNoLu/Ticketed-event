from flask import Blueprint, render_template

# khoi tao blueprint cho organizer
organizer_bp = Blueprint('organizer', __name__)

# trang index.html cua luyen se hien thi o duong dan /home
@organizer_bp.route('/home')
def index():
    return render_template("index.html")

@organizer_bp.route('/organizer')
def organizer_page():
    return render_template('organizer.html', active_nav='dashboard')

@organizer_bp.route('/organizer/events')
def organizer_events():
    return render_template('organizer.html', page='event.html', active_nav='events')

@organizer_bp.route('/organizer/tickets')
def organizer_tickets():
    return render_template('organizer.html', page='ticket_layout.html', active_nav='tickets')

@organizer_bp.route('/organizer/checkin')
def organizer_checkin():
    return render_template('organizer.html', page='checkin.html', active_nav='checkin')

@organizer_bp.route('/organizer/revenue')
def organizer_revenue():
    return render_template('organizer.html', page='revenue.html', active_nav='revenue')



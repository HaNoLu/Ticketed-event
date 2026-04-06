from flask import Blueprint, render_template

# blueprint cho khách và trang chính
main_bp = Blueprint('public', __name__)

@main_bp.route('/')
def home():
    return render_template('index.html')

@main_bp.route('/login')
def login():
    return render_template('login.html')

@main_bp.route('/register')
def register():
    return render_template('register.html')

@main_bp.route('/profile')
def profile():
    return render_template('profile.html')

@main_bp.route("/event-detail")
def event_detail():
    return render_template("event_detail.html")

@main_bp.route("/booking-detail")
def booking_detail():
    return render_template("booking_detail.html")
@main_bp.route("/tickets")
def tickets():
    return render_template("tickets.html")
# File: backend/src/routes/main_routes.py
from flask import Blueprint, render_template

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


@main_bp.route("/search-events")
def search_events():
    return render_template("search_events.html")


@main_bp.route("/history")
def history():
    return render_template("history.html")


@main_bp.route("/payment")
def payment():
    return render_template("payment.html")
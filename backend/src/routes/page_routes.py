from flask import Blueprint, render_template

page_bp = Blueprint("page", __name__)

@page_bp.route("/home")
def home():
    return render_template("index.html")

@page_bp.route("/event-detail")
def event_detail():
    return render_template("event_detail.html")

@page_bp.route("/booking-detail")
def booking_detail():
    return render_template("booking_detail.html")

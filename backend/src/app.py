import os
from flask import Flask, render_template

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, '../../frontend/src/templates')
STATIC_DIR = os.path.join(BASE_DIR, '../../frontend/src/static')
app = Flask(__name__,
            template_folder=FRONTEND_DIR,
            static_folder=STATIC_DIR)


@app.route('/')
def index():
    return render_template("index.html")

@app.route('/organizer')
def organizer_page():
    return render_template('organizer.html', active_nav='dashboard')

@app.route('/organizer/events')
def organizer_events():
    return render_template('organizer.html', page='event.html', active_nav='events')

@app.route('/organizer/tickets')
def organizer_tickets():
    return render_template('organizer.html', page='ticket_layout.html', active_nav='tickets')

@app.route('/organizer/checkin')
def organizer_checkin():
    return render_template('organizer.html', page='checkin.html', active_nav='checkin')

@app.route('/organizer/revenue')
def organizer_revenue():
    return render_template('organizer.html', page='revenue.html', active_nav='revenue')


if __name__ == '__main__':
    app.run(debug=True, port=8000)
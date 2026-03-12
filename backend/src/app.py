import os
from flask import Flask, render_template

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, '../../frontend/src')

app = Flask(__name__, template_folder=FRONTEND_DIR)


@app.route('/')
def home():

    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True, port=8000)
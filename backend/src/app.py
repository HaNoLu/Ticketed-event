# File: backend/src/app.py
import os
import sys

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from __init__ import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=8000)
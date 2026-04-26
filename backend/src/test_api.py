# File: backend/src/test_api.py
from app import create_app
from utils import EventController
import json

app = create_app()
with app.app_context():
    res, code = EventController.get_event_by_id(5)
    print(f"Status Code: {code}")
    print(json.dumps(res, indent=2))

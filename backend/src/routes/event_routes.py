# File: backend/src/routes/event_routes.py
from flask import Blueprint, jsonify, request
from utils import EventController

event_bp = Blueprint('events', __name__, url_prefix='/api/v1/events')


@event_bp.route('/<int:event_id>', methods=['GET'])
def event_detail(event_id):
    response_data, status_code = EventController.get_event_by_id(event_id)
    return jsonify(response_data), status_code


@event_bp.route('/search', methods=['GET'])
def search_events():
    keyword = request.args.get('keyword')
    date = request.args.get('date')
    response_data, status_code = EventController.search_events(keyword, date)
    return jsonify(response_data), status_code


@event_bp.route('/category/<string:category>', methods=['GET'])
def get_events_by_category(category):
    response_data, status_code = EventController.get_events_by_category(category)
    return jsonify(response_data), status_code


@event_bp.route('/<int:event_id>/seats', methods=['GET'])
def get_seats(event_id):
    response_data, status_code = EventController.get_seats(event_id)
    return jsonify(response_data), status_code


@event_bp.route('/featured', methods=['GET'])
def get_events_with_limit():
    limit_param = request.args.get('limit', default=4, type=int)
    response_data, status_code = EventController.get_featured_events(limit_param)
    return jsonify(response_data), status_code
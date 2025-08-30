from flask import Blueprint, request, jsonify
from models import FoodRequest, NGO, FoodItem
from utils.helpers import format_response, validate_required_fields, validate_datetime, json_serialize
import json
from datetime import datetime

request_bp = Blueprint('requests', __name__, url_prefix='/api/food-requests')


@request_bp.route('/', methods=['POST'])
def create_food_request():
    """Create a new food request"""
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['ngo_id', 'food_item_id', 'requested_quantity']
        is_valid, message = validate_required_fields(data, required_fields)

        if not is_valid:
            return jsonify(format_response(False, None, message, 400))

        # Validate NGO exists
        ngo = NGO.get_by_id(data['ngo_id'])
        if not ngo:
            return jsonify(format_response(False, None, "NGO not found", 404))

        # Validate food item exists and is available
        food_item = FoodItem.get_by_id(data['food_item_id'])
        if not food_item:
            return jsonify(format_response(False, None, "Food item not found", 404))

        if not food_item['is_available']:
            return jsonify(format_response(False, None, "Food item is not available", 400))

        # Validate requested quantity
        if float(data['requested_quantity']) <= 0:
            return jsonify(format_response(False, None, "Requested quantity must be greater than 0", 400))

        if float(data['requested_quantity']) > float(food_item['amount_in_kg']):
            return jsonify(format_response(False, None, "Requested quantity exceeds available amount", 400))

        # Create food request
        request_id = FoodRequest.create(data)

        if request_id:
            return jsonify(format_response(True, {"request_id": request_id}, "Food request created successfully", 201))
        else:
            return jsonify(format_response(False, None, "Failed to create food request", 500))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@request_bp.route('/<int:request_id>', methods=['GET'])
def get_food_request(request_id):
    """Get food request details by ID"""
    try:
        food_request = FoodRequest.get_by_id(request_id)

        if not food_request:
            return jsonify(format_response(False, None, "Food request not found", 404))

        return jsonify(format_response(True, food_request, "Food request details retrieved", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@request_bp.route('/ngo/<int:ngo_id>', methods=['GET'])
def get_requests_by_ngo(ngo_id):
    """Get all requests by a specific NGO"""
    try:
        # Validate NGO exists
        ngo = NGO.get_by_id(ngo_id)
        if not ngo:
            return jsonify(format_response(False, None, "NGO not found", 404))

        requests = FoodRequest.get_by_ngo(ngo_id)

        return jsonify(format_response(True, requests, "NGO requests retrieved successfully", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@request_bp.route('/hotel/<int:hotel_id>', methods=['GET'])
def get_requests_by_hotel(hotel_id):
    """Get all requests for a hotel's food items"""
    try:
        from models import HotelManager

        # Validate hotel exists
        hotel = HotelManager.get_by_id(hotel_id)
        if not hotel:
            return jsonify(format_response(False, None, "Hotel not found", 404))

        requests = FoodRequest.get_by_hotel(hotel_id)

        return jsonify(format_response(True, requests, "Hotel requests retrieved successfully", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@request_bp.route('/<int:request_id>/status', methods=['PUT'])
def update_request_status(request_id):
    """Update food request status"""
    try:
        data = request.get_json()

        # Validate required fields
        if 'status' not in data:
            return jsonify(format_response(False, None, "status field is required", 400))

        # Validate status value
        valid_statuses = ['pending', 'approved', 'rejected', 'completed']
        if data['status'] not in valid_statuses:
            return jsonify(
                format_response(False, None, f"Invalid status. Must be one of: {', '.join(valid_statuses)}", 400))

        # Check if request exists
        food_request = FoodRequest.get_by_id(request_id)
        if not food_request:
            return jsonify(format_response(False, None, "Food request not found", 404))

        # Validate pickup_date if provided
        pickup_date = data.get('pickup_date')
        if pickup_date and not validate_datetime(pickup_date):
            return jsonify(format_response(False, None, "Invalid pickup date format. Use YYYY-MM-DD HH:MM:SS", 400))

        # Update request status
        success = FoodRequest.update_status(request_id, data['status'], pickup_date)

        if success:
            return jsonify(
                format_response(True, {"request_id": request_id}, "Request status updated successfully", 200))
        else:
            return jsonify(format_response(False, None, "Failed to update request status", 500))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@request_bp.route('/', methods=['GET'])
def get_all_requests():
    """Get all food requests"""
    try:
        requests = FoodRequest.get_all()

        return jsonify(format_response(True, requests, "All requests retrieved successfully", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@request_bp.route('/status/<string:status>', methods=['GET'])
def get_requests_by_status(status):
    """Get requests by status"""
    try:
        # Validate status
        valid_statuses = ['pending', 'approved', 'rejected', 'completed']
        if status not in valid_statuses:
            return jsonify(
                format_response(False, None, f"Invalid status. Must be one of: {', '.join(valid_statuses)}", 400))

        query = """
        SELECT fr.*, fi.food_name, fi.food_type, fi.quantity as available_quantity,
               hm.hotel_name, hm.manager_name, ng.ngo_name, ng.contact_person
        FROM food_requests_table fr
        JOIN food_items_table fi ON fr.food_item_id = fi.id
        JOIN hotel_manager_table hm ON fi.hotel_id = hm.id
        JOIN ngo_table ng ON fr.ngo_id = ng.id
        WHERE fr.request_status = %s
        ORDER BY fr.request_date DESC
        """

        from database import db
        requests = db.execute_query(query, (status,))

        return jsonify(format_response(True, requests or [], f"Requests with status '{status}' retrieved", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))
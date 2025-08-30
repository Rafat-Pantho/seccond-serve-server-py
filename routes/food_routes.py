from flask import Blueprint, request, jsonify
from models import FoodItem, HotelManager
from utils.helpers import format_response, validate_required_fields, validate_date, validate_datetime, json_serialize
import json
from datetime import datetime

food_bp = Blueprint('food', __name__, url_prefix='/api/food-items')


@food_bp.route('/', methods=['POST'])
def create_food_item():
    """Create a new food item"""
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['hotel_id', 'food_name', 'food_type', 'quantity', 'unit', 'amount_in_kg', 'expiry_date',
                           'preparation_time']
        is_valid, message = validate_required_fields(data, required_fields)

        if not is_valid:
            return jsonify(format_response(False, None, message, 400))

        # Validate hotel exists
        hotel = HotelManager.get_by_id(data['hotel_id'])
        if not hotel:
            return jsonify(format_response(False, None, "Hotel not found", 404))

        # Validate food type
        valid_food_types = ['vegetarian', 'non_vegetarian', 'vegan']
        if data['food_type'] not in valid_food_types:
            return jsonify(
                format_response(False, None, f"Invalid food type. Must be one of: {', '.join(valid_food_types)}", 400))

        # Validate date formats
        if not validate_date(data['expiry_date']):
            return jsonify(format_response(False, None, "Invalid expiry date format. Use YYYY-MM-DD", 400))

        if not validate_datetime(data['preparation_time']):
            return jsonify(
                format_response(False, None, "Invalid preparation time format. Use YYYY-MM-DD HH:MM:SS", 400))

        # Create food item
        food_id = FoodItem.create(data)

        if food_id:
            return jsonify(format_response(True, {"food_id": food_id}, "Food item created successfully", 201))
        else:
            return jsonify(format_response(False, None, "Failed to create food item", 500))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@food_bp.route('/<int:food_id>', methods=['GET'])
def get_food_item(food_id):
    """Get food item details by ID"""
    try:
        food_item = FoodItem.get_by_id(food_id)

        if not food_item:
            return jsonify(format_response(False, None, "Food item not found", 404))

        return jsonify(format_response(True, food_item, "Food item details retrieved", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@food_bp.route('/hotel/<int:hotel_id>', methods=['GET'])
def get_food_items_by_hotel(hotel_id):
    """Get all food items for a specific hotel"""
    try:
        # Validate hotel exists
        hotel = HotelManager.get_by_id(hotel_id)
        if not hotel:
            return jsonify(format_response(False, None, "Hotel not found", 404))

        food_items = FoodItem.get_by_hotel(hotel_id)

        return jsonify(format_response(True, food_items, "Food items retrieved successfully", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@food_bp.route('/available', methods=['GET'])
def get_available_food_items():
    """Get all available food items"""
    try:
        food_items = FoodItem.get_available()

        return jsonify(format_response(True, food_items, "Available food items retrieved", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@food_bp.route('/<int:food_id>/availability', methods=['PUT'])
def update_food_availability(food_id):
    """Update food item availability"""
    try:
        data = request.get_json()

        # Validate required fields
        if 'is_available' not in data:
            return jsonify(format_response(False, None, "is_available field is required", 400))

        # Check if food item exists
        food_item = FoodItem.get_by_id(food_id)
        if not food_item:
            return jsonify(format_response(False, None, "Food item not found", 404))

        # Update availability
        success = FoodItem.update_availability(food_id, data['is_available'])

        if success:
            return jsonify(format_response(True, {"food_id": food_id}, "Food availability updated successfully", 200))
        else:
            return jsonify(format_response(False, None, "Failed to update food availability", 500))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@food_bp.route('/search', methods=['GET'])
def search_food_items():
    """Search food items with filters"""
    try:
        # Get query parameters
        food_type = request.args.get('food_type')
        city = request.args.get('city')

        # Base query for available items
        query = """
        SELECT fi.*, hm.hotel_name, hm.manager_name, hm.phone, hm.address, hm.city, hm.state
        FROM food_items_table fi
        JOIN hotel_manager_table hm ON fi.hotel_id = hm.id
        WHERE fi.is_available = TRUE AND fi.expiry_date > CURDATE()
        """
        params = []

        # Add filters
        if food_type:
            query += " AND fi.food_type = %s"
            params.append(food_type)

        if city:
            query += " AND hm.city LIKE %s"
            params.append(f"%{city}%")

        query += " ORDER BY fi.expiry_date ASC"

        from database import db
        food_items = db.execute_query(query, params if params else None)

        return jsonify(format_response(True, food_items or [], "Search results retrieved", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))
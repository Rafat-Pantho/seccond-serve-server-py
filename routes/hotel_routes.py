from flask import Blueprint, request, jsonify
from models import HotelManager
from utils.helpers import format_response, validate_required_fields, validate_email, json_serialize
import json

hotel_bp = Blueprint('hotel', __name__, url_prefix='/api/hotels')


@hotel_bp.route('/register', methods=['POST'])
def register_hotel():
    """Register a new hotel manager"""
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['hotel_name', 'manager_name', 'email', 'password']
        is_valid, message = validate_required_fields(data, required_fields)

        if not is_valid:
            return jsonify(format_response(False, None, message, 400))

        # Validate email format
        if not validate_email(data['email']):
            return jsonify(format_response(False, None, "Invalid email format", 400))

        # Check if email already exists
        existing_hotel = HotelManager.get_by_email(data['email'])
        if existing_hotel:
            return jsonify(format_response(False, None, "Email already registered", 409))

        # Create hotel manager
        hotel_id = HotelManager.create(data)

        if hotel_id:
            return jsonify(format_response(True, {"hotel_id": hotel_id}, "Hotel registered successfully", 201))
        else:
            return jsonify(format_response(False, None, "Failed to register hotel", 500))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@hotel_bp.route('/login', methods=['POST'])
def login_hotel():
    """Hotel manager login"""
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['email', 'password']
        is_valid, message = validate_required_fields(data, required_fields)

        if not is_valid:
            return jsonify(format_response(False, None, message, 400))

        # Get hotel by email
        hotel = HotelManager.get_by_email(data['email'])

        if not hotel:
            return jsonify(format_response(False, None, "Invalid email or password", 401))

        # In production, use proper password hashing (bcrypt)
        if hotel['password'] != data['password']:
            return jsonify(format_response(False, None, "Invalid email or password", 401))

        if not hotel['is_active']:
            return jsonify(format_response(False, None, "Account is deactivated", 401))

        # Remove password from response
        hotel_data = {k: v for k, v in hotel.items() if k != 'password'}

        return jsonify(format_response(True, hotel_data, "Login successful", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@hotel_bp.route('/<int:hotel_id>', methods=['GET'])
def get_hotel(hotel_id):
    """Get hotel manager details by ID"""
    try:
        hotel = HotelManager.get_by_id(hotel_id)

        if not hotel:
            return jsonify(format_response(False, None, "Hotel not found", 404))

        # Remove password from response
        hotel_data = {k: v for k, v in hotel.items() if k != 'password'}

        return jsonify(format_response(True, hotel_data, "Hotel details retrieved", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@hotel_bp.route('/', methods=['GET'])
def get_all_hotels():
    """Get all active hotels"""
    try:
        hotels = HotelManager.get_all()

        if hotels:
            # Remove passwords from response
            hotels_data = [{k: v for k, v in hotel.items() if k != 'password'} for hotel in hotels]
            return jsonify(format_response(True, hotels_data, "Hotels retrieved successfully", 200))
        else:
            return jsonify(format_response(True, [], "No hotels found", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@hotel_bp.route('/<int:hotel_id>', methods=['PUT'])
def update_hotel(hotel_id):
    """Update hotel manager details"""
    try:
        data = request.get_json()

        # Check if hotel exists
        hotel = HotelManager.get_by_id(hotel_id)
        if not hotel:
            return jsonify(format_response(False, None, "Hotel not found", 404))

        # Remove fields that shouldn't be updated directly
        update_data = {k: v for k, v in data.items() if k not in ['id', 'registration_date', 'password']}

        if not update_data:
            return jsonify(format_response(False, None, "No valid fields to update", 400))

        # Validate email if provided
        if 'email' in update_data and not validate_email(update_data['email']):
            return jsonify(format_response(False, None, "Invalid email format", 400))

        # Update hotel
        success = HotelManager.update(hotel_id, update_data)

        if success:
            return jsonify(format_response(True, {"hotel_id": hotel_id}, "Hotel updated successfully", 200))
        else:
            return jsonify(format_response(False, None, "Failed to update hotel", 500))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))
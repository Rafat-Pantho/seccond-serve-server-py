from flask import Blueprint, request, jsonify
from models import NGO
from utils.helpers import format_response, validate_required_fields, validate_email, json_serialize
import json

ngo_bp = Blueprint('ngo', __name__, url_prefix='/api/ngos')


@ngo_bp.route('/register', methods=['POST'])
def register_ngo():
    """Register a new NGO"""
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['ngo_name', 'contact_person', 'email', 'password']
        is_valid, message = validate_required_fields(data, required_fields)

        if not is_valid:
            return jsonify(format_response(False, None, message, 400))

        # Validate email format
        if not validate_email(data['email']):
            return jsonify(format_response(False, None, "Invalid email format", 400))

        # Check if email already exists
        existing_ngo = NGO.get_by_email(data['email'])
        if existing_ngo:
            return jsonify(format_response(False, None, "Email already registered", 409))

        # Create NGO
        ngo_id = NGO.create(data)

        if ngo_id:
            return jsonify(format_response(True, {"ngo_id": ngo_id}, "NGO registered successfully", 201))
        else:
            return jsonify(format_response(False, None, "Failed to register NGO", 500))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@ngo_bp.route('/login', methods=['POST'])
def login_ngo():
    """NGO login"""
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['email', 'password']
        is_valid, message = validate_required_fields(data, required_fields)

        if not is_valid:
            return jsonify(format_response(False, None, message, 400))

        # Get NGO by email
        ngo = NGO.get_by_email(data['email'])

        if not ngo:
            return jsonify(format_response(False, None, "Invalid email or password", 401))

        # In production, use proper password hashing (bcrypt)
        if ngo['password'] != data['password']:
            return jsonify(format_response(False, None, "Invalid email or password", 401))

        if not ngo['is_active']:
            return jsonify(format_response(False, None, "Account is deactivated", 401))

        # Remove password from response
        ngo_data = {k: v for k, v in ngo.items() if k != 'password'}

        return jsonify(format_response(True, ngo_data, "Login successful", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@ngo_bp.route('/<int:ngo_id>', methods=['GET'])
def get_ngo(ngo_id):
    """Get NGO details by ID"""
    try:
        ngo = NGO.get_by_id(ngo_id)

        if not ngo:
            return jsonify(format_response(False, None, "NGO not found", 404))

        # Remove password from response
        ngo_data = {k: v for k, v in ngo.items() if k != 'password'}

        return jsonify(format_response(True, ngo_data, "NGO details retrieved", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))


@ngo_bp.route('/', methods=['GET'])
def get_all_ngos():
    """Get all active NGOs"""
    try:
        ngos = NGO.get_all()

        if ngos:
            # Remove passwords from response
            ngos_data = [{k: v for k, v in ngo.items() if k != 'password'} for ngo in ngos]
            return jsonify(format_response(True, ngos_data, "NGOs retrieved successfully", 200))
        else:
            return jsonify(format_response(True, [], "No NGOs found", 200))

    except Exception as e:
        return jsonify(format_response(False, None, f"Server error: {str(e)}", 500))
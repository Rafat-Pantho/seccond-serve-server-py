from database import db
from datetime import datetime, date
import json


class HotelManager:
    """Hotel Manager model class"""

    @staticmethod
    def create(hotel_data):
        """Create a new hotel manager"""
        query = """
        INSERT INTO hotel_manager_table 
        (hotel_name, manager_name, email, password, phone, address, city, state, postal_code)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            hotel_data['hotel_name'], hotel_data['manager_name'], hotel_data['email'],
            hotel_data['password'], hotel_data.get('phone'), hotel_data.get('address'),
            hotel_data.get('city'), hotel_data.get('state'), hotel_data.get('postal_code')
        )
        return db.execute_insert(query, params)

    @staticmethod
    def get_by_id(hotel_id):
        """Get hotel manager by ID"""
        query = "SELECT * FROM hotel_manager_table WHERE id = %s"
        result = db.execute_query(query, (hotel_id,))
        return result[0] if result else None

    @staticmethod
    def get_by_email(email):
        """Get hotel manager by email"""
        query = "SELECT * FROM hotel_manager_table WHERE email = %s"
        result = db.execute_query(query, (email,))
        return result[0] if result else None

    @staticmethod
    def get_all():
        """Get all hotel managers"""
        query = "SELECT * FROM hotel_manager_table WHERE is_active = TRUE"
        return db.execute_query(query)

    @staticmethod
    def update(hotel_id, update_data):
        """Update hotel manager data"""
        set_clause = ", ".join([f"{key} = %s" for key in update_data.keys()])
        query = f"UPDATE hotel_manager_table SET {set_clause} WHERE id = %s"
        params = list(update_data.values()) + [hotel_id]
        return db.execute_query(query, params, fetch=False)


class NGO:
    """NGO model class"""

    @staticmethod
    def create(ngo_data):
        """Create a new NGO"""
        query = """
        INSERT INTO ngo_table 
        (ngo_name, contact_person, email, password, phone, address, city, state, postal_code, license_number)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            ngo_data['ngo_name'], ngo_data['contact_person'], ngo_data['email'],
            ngo_data['password'], ngo_data.get('phone'), ngo_data.get('address'),
            ngo_data.get('city'), ngo_data.get('state'), ngo_data.get('postal_code'),
            ngo_data.get('license_number')
        )
        return db.execute_insert(query, params)

    @staticmethod
    def get_by_id(ngo_id):
        """Get NGO by ID"""
        query = "SELECT * FROM ngo_table WHERE id = %s"
        result = db.execute_query(query, (ngo_id,))
        return result[0] if result else None

    @staticmethod
    def get_by_email(email):
        """Get NGO by email"""
        query = "SELECT * FROM ngo_table WHERE email = %s"
        result = db.execute_query(query, (email,))
        return result[0] if result else None

    @staticmethod
    def get_all():
        """Get all NGOs"""
        query = "SELECT * FROM ngo_table WHERE is_active = TRUE"
        return db.execute_query(query)


class FoodItem:
    """Food Item model class"""

    @staticmethod
    def create(food_data):
        """Create a new food item"""
        query = """
        INSERT INTO food_items_table 
        (hotel_id, food_name, food_type, quantity, unit, amount_in_kg, expiry_date, preparation_time, description)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            food_data['hotel_id'], food_data['food_name'], food_data['food_type'],
            food_data['quantity'], food_data['unit'], food_data['amount_in_kg'],
            food_data['expiry_date'], food_data['preparation_time'], food_data.get('description')
        )
        return db.execute_insert(query, params)

    @staticmethod
    def get_by_id(food_id):
        """Get food item by ID"""
        query = """
        SELECT fi.*, hm.hotel_name, hm.manager_name 
        FROM food_items_table fi
        JOIN hotel_manager_table hm ON fi.hotel_id = hm.id
        WHERE fi.id = %s
        """
        result = db.execute_query(query, (food_id,))
        return result[0] if result else None

    @staticmethod
    def get_by_hotel(hotel_id):
        """Get all food items by hotel"""
        query = "SELECT * FROM food_items_table WHERE hotel_id = %s AND is_available = TRUE"
        return db.execute_query(query, (hotel_id,))

    @staticmethod
    def get_available():
        """Get all available food items"""
        query = """
        SELECT fi.*, hm.hotel_name, hm.manager_name, hm.phone, hm.address 
        FROM food_items_table fi
        JOIN hotel_manager_table hm ON fi.hotel_id = hm.id
        WHERE fi.is_available = TRUE AND fi.expiry_date > CURDATE()
        ORDER BY fi.expiry_date ASC
        """
        return db.execute_query(query)

    @staticmethod
    def update_availability(food_id, is_available):
        """Update food item availability"""
        query = "UPDATE food_items_table SET is_available = %s WHERE id = %s"
        return db.execute_query(query, (is_available, food_id), fetch=False)


class FoodRequest:
    """Food Request model class"""

    @staticmethod
    def create(request_data):
        """Create a new food request"""
        query = """
        INSERT INTO food_requests_table 
        (ngo_id, food_item_id, requested_quantity, notes)
        VALUES (%s, %s, %s, %s)
        """
        params = (
            request_data['ngo_id'], request_data['food_item_id'],
            request_data['requested_quantity'], request_data.get('notes')
        )
        return db.execute_insert(query, params)

    @staticmethod
    def get_by_id(request_id):
        """Get food request by ID"""
        query = """
        SELECT fr.*, fi.food_name, fi.food_type, fi.quantity as available_quantity,
               hm.hotel_name, hm.manager_name, hm.phone as hotel_phone,
               ng.ngo_name, ng.contact_person, ng.phone as ngo_phone
        FROM food_requests_table fr
        JOIN food_items_table fi ON fr.food_item_id = fi.id
        JOIN hotel_manager_table hm ON fi.hotel_id = hm.id
        JOIN ngo_table ng ON fr.ngo_id = ng.id
        WHERE fr.id = %s
        """
        result = db.execute_query(query, (request_id,))
        return result[0] if result else None

    @staticmethod
    def get_by_ngo(ngo_id):
        """Get all requests by NGO"""
        query = """
        SELECT fr.*, fi.food_name, fi.food_type, fi.quantity as available_quantity,
               hm.hotel_name, hm.manager_name
        FROM food_requests_table fr
        JOIN food_items_table fi ON fr.food_item_id = fi.id
        JOIN hotel_manager_table hm ON fi.hotel_id = hm.id
        WHERE fr.ngo_id = %s
        ORDER BY fr.request_date DESC
        """
        return db.execute_query(query, (ngo_id,))

    @staticmethod
    def get_by_hotel(hotel_id):
        """Get all requests for a hotel's food items"""
        query = """
        SELECT fr.*, fi.food_name, fi.food_type, 
               ng.ngo_name, ng.contact_person, ng.phone as ngo_phone
        FROM food_requests_table fr
        JOIN food_items_table fi ON fr.food_item_id = fi.id
        JOIN ngo_table ng ON fr.ngo_id = ng.id
        WHERE fi.hotel_id = %s
        ORDER BY fr.request_date DESC
        """
        return db.execute_query(query, (hotel_id,))

    @staticmethod
    def update_status(request_id, status, pickup_date=None):
        """Update request status"""
        if pickup_date:
            query = "UPDATE food_requests_table SET request_status = %s, pickup_date = %s WHERE id = %s"
            params = (status, pickup_date, request_id)
        else:
            query = "UPDATE food_requests_table SET request_status = %s WHERE id = %s"
            params = (status, request_id)

        return db.execute_query(query, params, fetch=False)

    @staticmethod
    def get_all():
        """Get all food requests"""
        query = """
        SELECT fr.*, fi.food_name, fi.food_type, fi.quantity as available_quantity,
               hm.hotel_name, hm.manager_name, ng.ngo_name, ng.contact_person
        FROM food_requests_table fr
        JOIN food_items_table fi ON fr.food_item_id = fi.id
        JOIN hotel_manager_table hm ON fi.hotel_id = hm.id
        JOIN ngo_table ng ON fr.ngo_id = ng.id
        ORDER BY fr.request_date DESC
        """
        return db.execute_query(query)
from flask import Flask, jsonify
from flask_cors import CORS
import logging
from datetime import datetime
import json

# Import configuration
from config import Config

# Import database
from database import db

# Import routes
from routes.hotel_routes import hotel_bp
from routes.ngo_routes import ngo_bp
from routes.food_routes import food_bp
from routes.request_routes import request_bp

# Import utilities
from utils.helpers import format_response, json_serialize

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_app():
    """Application factory function"""
    app = Flask(__name__)

    # Configure Flask app
    app.config['SECRET_KEY'] = Config.SECRET_KEY
    app.config['DEBUG'] = Config.DEBUG

    # Enable CORS for cross-origin requests from Java application
    CORS(app, origins=['*'])  # In production, specify exact origins

    # Configure JSON serialization for datetime and decimal objects (Flask 2.2+ compatible)
    from flask.json.provider import DefaultJSONProvider

    class CustomJSONProvider(DefaultJSONProvider):
        def default(self, obj):
            try:
                return json_serialize(obj)
            except TypeError:
                return super().default(obj)

    app.json = CustomJSONProvider(app)

    # Register blueprints
    app.register_blueprint(hotel_bp)
    app.register_blueprint(ngo_bp)
    app.register_blueprint(food_bp)
    app.register_blueprint(request_bp)

    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify(format_response(True, {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "database": "connected" if db.connection and db.connection.is_connected() else "disconnected"
        }, "Server is running"))

    # Root endpoint
    @app.route('/', methods=['GET'])
    def root():
        """Root endpoint"""
        return jsonify(format_response(True, {
            "service": "SecondServe API Server",
            "version": "1.0.0",
            "endpoints": {
                "hotels": "/api/hotels/",
                "ngos": "/api/ngos/",
                "food_items": "/api/food-items/",
                "food_requests": "/api/food-requests/",
                "health": "/health"
            }
        }, "SecondServe API Server is running"))

    # Global error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify(format_response(False, None, "Endpoint not found", 404))

    @app.errorhandler(405)
    def method_not_allowed_error(error):
        return jsonify(format_response(False, None, "Method not allowed", 405))

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify(format_response(False, None, "Internal server error", 500))

    @app.errorhandler(400)
    def bad_request_error(error):
        return jsonify(format_response(False, None, "Bad request", 400))

    # Before each request - Ensure database connection
    @app.before_request
    def ensure_database_connection():
        """Ensure database connection before each request"""
        if not db.connection or not db.connection.is_connected():
            logger.warning("Database connection lost, reconnecting...")
            db.connect()

    return app


def main():
    """Main function to run the application"""
    app = create_app()

    # Initialize database connection
    logger.info("Starting SecondServe API Server...")
    if not db.connect():
        logger.error("Failed to connect to database. Please check your configuration.")
        return

    logger.info(f"Server starting on {Config.FLASK_HOST}:{Config.FLASK_PORT}")
    logger.info(f"Debug mode: {Config.DEBUG}")

    try:
        app.run(
            host=Config.FLASK_HOST,
            port=Config.FLASK_PORT,
            debug=Config.DEBUG,
            threaded=True
        )
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}")
    finally:
        db.disconnect()
        logger.info("Database connection closed")


if __name__ == '__main__':
    main()
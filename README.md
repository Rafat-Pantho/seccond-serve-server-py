# SecondServe API Server

A Python Flask-based REST API server for the SecondServe food donation platform connecting hotels with NGOs.

## Project Structure

```
secondserve-server-py/
├── app.py                 # Main Flask application
├── config.py             # Configuration management
├── database.py           # Database connection and queries
├── models.py             # Data models for all entities
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables
├── README.md            # This file
├── routes/              # API route handlers
│   ├── __init__.py
│   ├── hotel_routes.py   # Hotel management endpoints
│   ├── ngo_routes.py     # NGO management endpoints
│   ├── food_routes.py    # Food item endpoints
│   └── request_routes.py # Food request endpoints
└── utils/               # Utility functions
    ├── __init__.py
    └── helpers.py        # Helper functions
```

## Setup Instructions

### 1. Prerequisites
- Python 3.9 or 3.10 (recommended)
- MySQL Server running
- PyCharm IDE (optional but recommended)

### 2. Virtual Environment Setup

#### Option A: Using PyCharm
1. Open PyCharm
2. File → New Project
3. Select "Pure Python"
4. Set location to your desired path
5. Choose "New environment using Virtualenv"
6. Select Python 3.9/3.10 interpreter
7. Click "Create"

#### Option B: Using Terminal
```bash
# Create virtual environment
python3.9 -m venv secondserve-server-py
cd secondserve-server-py
source bin/activate  # Linux/Mac
# or: Scripts\activate  # Windows
```

### 3. Install Dependencies
```bash
# Make sure virtual environment is activated
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Database Setup
1. Make sure MySQL is running
2. Create database and user (if not already done):
```sql
CREATE DATABASE secondserve_db;
CREATE USER 'second_serve'@'localhost' IDENTIFIED BY 'second_serve';
GRANT ALL PRIVILEGES ON secondserve_db.* TO 'second_serve'@'localhost';
FLUSH PRIVILEGES;
```

3. Run your existing SQL schema creation script

### 5. Environment Configuration
1. Copy `.env.example` to `.env` (or create `.env` file)
2. Update database credentials if different:
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=second_serve
DB_PASSWORD=second_serve
DB_NAME=secondserve_db
```

### 6. Running the Server
```bash
# Activate virtual environment if not already active
source bin/activate  # Linux/Mac
# or: Scripts\activate  # Windows

# Run the server
python app.py
```

The server will start on `http://0.0.0.0:5000` by default.

## API Endpoints

### Health Check
- `GET /health` - Server health status
- `GET /` - API information

### Hotel Management
- `POST /api/hotels/register` - Register new hotel
- `POST /api/hotels/login` - Hotel login
- `GET /api/hotels/` - Get all hotels
- `GET /api/hotels/{id}` - Get hotel by ID
- `PUT /api/hotels/{id}` - Update hotel details

### NGO Management
- `POST /api/ngos/register` - Register new NGO
- `POST /api/ngos/login` - NGO login
- `GET /api/ngos/` - Get all NGOs
- `GET /api/ngos/{id}` - Get NGO by ID

### Food Items
- `POST /api/food-items/` - Create new food item
- `GET /api/food-items/{id}` - Get food item by ID
- `GET /api/food-items/hotel/{hotel_id}` - Get hotel's food items
- `GET /api/food-items/available` - Get all available food items
- `GET /api/food-items/search` - Search food items with filters
- `PUT /api/food-items/{id}/availability` - Update food availability

### Food Requests
- `POST /api/food-requests/` - Create new food request
- `GET /api/food-requests/{id}` - Get request by ID
- `GET /api/food-requests/` - Get all requests
- `GET /api/food-requests/ngo/{ngo_id}` - Get NGO's requests
- `GET /api/food-requests/hotel/{hotel_id}` - Get hotel's requests
- `GET /api/food-requests/status/{status}` - Get requests by status
- `PUT /api/food-requests/{id}/status` - Update request status

## Response Format

All API responses follow this standard format:
```json
{
    "success": true/false,
    "message": "Description of the result",
    "data": {...},
    "timestamp": "2024-01-01T12:00:00"
}
```

## Development Notes

### For Team Collaboration
1. Always work within the virtual environment
2. Keep `requirements.txt` updated when adding new packages
3. Use environment variables for configuration
4. Follow the established code structure

### Database Connection
- The server uses connection pooling
- Automatic reconnection on connection loss
- All queries use parameterized statements for security

### Error Handling
- Comprehensive error handling throughout
- Detailed logging for debugging
- Standard HTTP status codes

### Security Notes
- CORS enabled for cross-origin requests
- Input validation on all endpoints
- SQL injection prevention with parameterized queries
- Password handling (consider bcrypt for production)

## Testing

```bash
# Install test dependencies
pip install pytest pytest-flask

# Run tests (when test files are created)
python -m pytest
```

## Production Considerations

1. **Security**:
   - Use environment variables for secrets
   - Implement proper password hashing
   - Use HTTPS
   - Restrict CORS origins

2. **Performance**:
   - Database connection pooling
   - Caching for frequent queries
   - Rate limiting

3. **Monitoring**:
   - Structured logging
   - Health checks
   - Error tracking

## Troubleshooting

### Common Issues

1. **Database Connection Failed**:
   - Check MySQL service is running
   - Verify credentials in `.env`
   - Check firewall settings

2. **Import Errors**:
   - Ensure virtual environment is activated
   - Verify all requirements are installed

3. **Port Already in Use**:
   - Change `FLASK_PORT` in `.env`
   - Kill existing processes using the port

### Logs
Check console output for detailed error messages and debugging information.
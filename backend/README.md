# NutriPlot AI - Backend API

Agricultural field management and nutrient deficiency detection API built with FastAPI.

## 🚀 Quick Start

### Prerequisites
- Python 3.13.3
- PostgreSQL 15.x or 16.x with PostGIS extension
- pip 25.1.1+

### Installation

1. **Navigate to backend directory**
```bash
cd backend
```

2. **Create and activate virtual environment**
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\Activate.ps1

# Activate (Mac/Linux)
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
# Copy example env file
cp .env.example .env

# Edit .env with your actual credentials
# Update DATABASE_URL, SUPABASE credentials, etc.
```

5. **Run the application**
```bash
# Development mode with auto-reload
python main.py

# Or using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

6. **Access the API**
- API: http://localhost:8000
- Swagger UI Documentation: http://localhost:8000/docs
- ReDoc Documentation: http://localhost:8000/redoc

## 📁 Project Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── .env.example          # Example environment variables
├── models/               # SQLAlchemy database models
├── schemas/              # Pydantic validation schemas
├── routes/               # API endpoint routes
├── services/             # Business logic layer
├── utils/                # Helper functions
└── tests/                # Test suite
```

## 🔧 Configuration

### Environment Variables

See `.env.example` for all available configuration options:

- **DATABASE_URL**: PostgreSQL connection string with PostGIS
- **JWT_SECRET_KEY**: Secret key for JWT token generation
- **SUPABASE_URL/KEY**: Supabase project credentials for storage
- **CORS_ORIGINS**: Allowed frontend domains

### Database Setup

1. Create PostgreSQL database with PostGIS:
```sql
CREATE DATABASE nutriplot;
\c nutriplot
CREATE EXTENSION postgis;
```

2. Update `DATABASE_URL` in `.env`

3. Run database migrations (coming soon):
```bash
alembic upgrade head
```

## 🧪 Testing

### Phase 14: Comprehensive Testing Suite ✅

**Total Tests:** 76 tests (all passing)

```bash
# Run all test suites
pytest test_unit.py test_integration_simple.py test_api_standalone.py -v

# Run specific test suite
pytest test_unit.py -v                    # Unit tests (38 tests)
pytest test_integration_simple.py -v      # Integration tests (14 tests)
pytest test_api_standalone.py -v          # API tests (24 tests)

# Run with coverage report
pytest test_unit.py test_integration_simple.py test_api_standalone.py \
  --cov=utils --cov=models --cov=schemas \
  --cov-report=term --cov-report=html
```

### Test Coverage:
- **Unit Tests:** 38 tests - Input validation, security, geospatial
- **Integration Tests:** 14 tests - Complete workflows
- **API Tests:** 24 tests - API patterns and structures
- **Security Tests:** 29 tests - XSS, SQL injection, rate limiting
- **Coverage:** 69% on validators, 77% on exceptions

See [PHASE_14_GUIDE.md](PHASE_14_GUIDE.md) for detailed testing documentation.

## 📚 API Documentation

### Authentication Endpoints
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get JWT token
- `GET /api/v1/auth/me` - Get current user info

### Field Management
- `POST /api/v1/fields` - Create new field
- `GET /api/v1/fields` - List user's fields
- `GET /api/v1/fields/{id}` - Get field details
- `PATCH /api/v1/fields/{id}` - Update field
- `DELETE /api/v1/fields/{id}` - Delete field

### Scan & Diagnosis
- `POST /api/v1/scans` - Upload leaf image for analysis
- `GET /api/v1/scans` - List scans
- `GET /api/v1/scans/{id}` - Get scan details

### Prescriptions
- `GET /api/v1/prescriptions/{field_id}` - Get fertilizer prescription

## 🏗️ Development

### Adding New Endpoints

1. Define Pydantic schemas in `schemas/`
2. Create database models in `models/`
3. Implement business logic in `services/`
4. Add API routes in `routes/`
5. Include router in `main.py`

### Code Style

```bash
# Format code
black .

# Lint code
pylint **/*.py
```

## 🚢 Deployment

### Production Configuration

1. Set `DEBUG=False` in `.env`
2. Use strong random `JWT_SECRET_KEY`
3. Update `CORS_ORIGINS` with production domain
4. Configure production database

### Running in Production

```bash
# Using uvicorn with workers
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

# Or using gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 👥 Team

**Backend Developer**: Person 1

## 📄 License

Part of NutriPlot AI Project

## 🐛 Troubleshooting

### Common Issues

**Import errors after installing packages**
- Make sure virtual environment is activated
- Verify packages in requirements.txt are installed

**Database connection errors**
- Check PostgreSQL is running
- Verify DATABASE_URL in .env
- Ensure PostGIS extension is enabled

**CORS errors from frontend**
- Add frontend URL to CORS_ORIGINS in .env
- Restart backend server after .env changes

For more help, see the team documentation in `/docs` folder.

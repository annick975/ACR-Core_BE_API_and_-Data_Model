# ACR Core Backend API and Data Model

## Overview
This is the foundational Django REST API for the Automated Cyber Resilience (ACR) system. It provides secure endpoints for ingesting system data from Windows client endpoints using JWT authentication and PostgreSQL database.

## Features
- **Agent Management**: Track Windows systems with unique identifiers
- **System Snapshots**: Store JSON data containing installed software, running processes, and services
- **JWT Authentication**: Secure API access with JSON Web Tokens
- **PostgreSQL Database**: Production-ready database with optimized queries
- **RESTful API**: Clean, documented API endpoints
- **Admin Interface**: Django admin for data management

## Technology Stack
- **Backend**: Python 3.11+, Django 5.2.5
- **API Framework**: Django REST Framework 3.16.1
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Database**: PostgreSQL (with psycopg2-binary)
- **Development**: SQLite fallback option

## Project Structure
```
acr_project/
├── core/                   # Django project settings
│   ├── settings.py        # Main configuration
│   ├── urls.py           # Root URL configuration
│   └── wsgi.py           # WSGI application
├── acr/                   # Main application
│   ├── models.py         # Agent and SystemSnapshot models
│   ├── serializers.py    # DRF serializers
│   ├── views.py          # API views
│   ├── urls.py           # App URL patterns
│   ├── admin.py          # Admin configuration
│   └── management/       # Custom management commands
├── requirements.txt       # Python dependencies
└── manage.py             # Django management script
```

## Quick Start

### 1. Environment Setup
```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### 2. Database Configuration

#### Option A: PostgreSQL (Production)
1. Install PostgreSQL and create database:
```sql
CREATE DATABASE acr_database;
CREATE USER acr_user WITH PASSWORD 'acr_password';
GRANT ALL PRIVILEGES ON DATABASE acr_database TO acr_user;
```

2. Update `core/settings.py` if needed (already configured)

#### Option B: SQLite (Development)
Uncomment the SQLite configuration in `core/settings.py` and comment out PostgreSQL config.

### 3. Database Migration
```bash
# Create and apply migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Create sample data (optional)
python manage.py create_sample_data --agents 5 --snapshots-per-agent 3
```

### 4. Run Development Server
```bash
python manage.py runserver
```

## API Endpoints

### Authentication
- `POST /api/auth/token/` - Obtain JWT token pair
- `POST /api/auth/token/refresh/` - Refresh access token
- `POST /api/auth/legacy-token/` - Legacy token auth (backward compatibility)

### Core Endpoints
- `POST /api/snapshots/submit/` - Submit system snapshot (authenticated)
- `GET /api/snapshots/` - List all snapshots (authenticated)
- `GET /api/snapshots/<id>/` - Get specific snapshot (authenticated)
- `GET /api/agents/` - List all agents (authenticated)
- `GET /api/agents/<agent_id>/` - Get agent details (authenticated)
- `GET /api/status/` - API health check (public)

## API Usage Examples

### 1. Obtain JWT Token
```bash
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "acr_agent", "password": "agent_password_123"}'
```

Response:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### 2. Submit System Snapshot
```bash
curl -X POST http://localhost:8000/api/snapshots/submit/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "agent_id": "hostname-123",
    "snapshot_data": {
      "installed_software": [
        {"name": "Chrome", "version": "108.0", "publisher": "Google"}
      ],
      "running_processes": [
        {"name": "chrome.exe", "pid": 1234, "memory_usage": "200MB"}
      ],
      "services": [
        {"name": "Windows Update", "status": "Running"}
      ]
    }
  }'
```

### 3. List Agents
```bash
curl -X GET http://localhost:8000/api/agents/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Data Models

### Agent Model
Represents a Windows system/endpoint:
- `agent_id`: Unique identifier (e.g., "hostname-123")
- `hostname`: System hostname
- `ip_address`: IP address
- `operating_system`: OS type (default: "Windows")
- `os_version`: OS version details
- `last_seen`: Last activity timestamp
- `is_active`: Active status

### SystemSnapshot Model
Stores system data snapshots:
- `agent`: Foreign key to Agent
- `timestamp`: Creation timestamp
- `data`: JSON field with system information
- `snapshot_type`: Type (full/incremental/security)
- `processing_status`: Processing status
- `data_size`: Size of JSON data

## Expected Data Format

The API expects snapshot data in this format:
```json
{
  "agent_id": "hostname-123",
  "snapshot_data": {
    "installed_software": [
      {
        "name": "Software Name",
        "version": "1.0.0",
        "publisher": "Publisher Name"
      }
    ],
    "running_processes": [
      {
        "name": "process.exe",
        "pid": 1234,
        "memory_usage": "100MB",
        "cpu_usage": "5%"
      }
    ],
    "services": [
      {
        "name": "Service Name",
        "status": "Running",
        "startup_type": "Automatic"
      }
    ]
  }
}
```

## Development Commands

```bash
# Create sample data
python manage.py create_sample_data --agents 10 --snapshots-per-agent 5

# Clear and recreate sample data
python manage.py create_sample_data --clear --agents 5

# Run tests
python manage.py test

# Collect static files
python manage.py collectstatic

# Check for issues
python manage.py check
```

## Admin Interface

Access Django admin at `http://localhost:8000/admin/` with superuser credentials.

Default test users created by sample data command:
- **Admin**: `acr_admin` / `acr_password_123`
- **Agent**: `acr_agent` / `agent_password_123`

## Security Features

- JWT token authentication with configurable expiration
- Token refresh mechanism
- Secure password validation
- CSRF protection
- SQL injection protection via Django ORM
- Input validation and sanitization

## Production Deployment

1. Set `DEBUG = False` in settings
2. Configure proper `SECRET_KEY`
3. Set up PostgreSQL database
4. Configure static files serving
5. Use HTTPS in production
6. Set proper `ALLOWED_HOSTS`
7. Configure logging
8. Use environment variables for sensitive settings

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Ensure PostgreSQL is running
   - Check database credentials in settings
   - Verify database exists

2. **JWT Token Issues**
   - Check token expiration
   - Verify token format in Authorization header
   - Ensure proper Bearer prefix

3. **Migration Issues**
   - Delete migration files and recreate: `python manage.py makemigrations`
   - Reset database if needed

## Contributing

1. Follow Django coding standards
2. Add tests for new features
3. Update documentation
4. Use meaningful commit messages

## License

This project is part of the Automated Cyber Resilience (ACR) system development.

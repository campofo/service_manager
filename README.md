# Fairgreen Service Management System

A comprehensive multi-user client service management system built with Flask for tracking equipment repairs and service requests.

## Features

### 🎯 Multi-User Role-Based System
- **Admin**: Full system access, user management, analytics
- **Service Delivery Officer**: Device intake/collection, inventory access
- **Client**: Submit and view own service requests

### 🛠️ Core Functionality
- **Device Intake**: Log equipment for service with digital signatures
- **Device Collection**: Complete service and release equipment  
- **Inventory Management**: Track equipment status and location
- **Admin Dashboard**: System analytics and user management
- **RESTful API**: Full CRUD operations for integration

### 🔒 Security Features
- Password hashing with Werkzeug
- Role-based access control decorators
- CSRF protection via Flask-WTF
- Secure session management
- Input validation and sanitization

### 🎨 Modern UI/UX
- Bootstrap 5 dark theme with green accents
- Mobile-responsive design
- Professional branding for Fairgreen Limited
- HTML5 canvas for digital signatures
- Interactive dashboards and analytics

## Technology Stack

### Backend
- **Flask 2.3.3** - Web framework
- **SQLAlchemy 3.0.5** - ORM and database management
- **Flask-Login** - Session management
- **Flask-WTF** - Form handling and CSRF protection
- **Flask-Migrate** - Database migrations
- **PyMySQL 1.1.0** - MySQL database connector

### Frontend
- **Bootstrap 5** - UI framework with dark theme
- **Bootstrap Icons** - Icon library
- **HTML5 Canvas** - Digital signature capture
- **Vanilla JavaScript** - Interactive features

### Database
- **SQLite** (Development) / **MySQL** (Production)
- Properly normalized schema with foreign keys
- Enum types for status management

## Project Structure

```
fairgreen/
├── fairgreen/                    # Main application package
│   ├── __init__.py              # Flask app factory
│   ├── config.py                # Configuration classes
│   ├── extensions.py            # Flask extensions
│   ├── models.py                # SQLAlchemy models
│   ├── auth/                    # Authentication blueprint
│   │   ├── __init__.py
│   │   ├── routes.py
│   │   ├── forms.py
│   │   └── utils.py
│   ├── admin/                   # Admin blueprint
│   ├── service/                 # Service management blueprint
│   ├── inventory/               # Inventory management blueprint
│   ├── api/                     # RESTful API blueprint
│   ├── static/                  # Static assets
│   │   ├── css/
│   │   ├── js/
│   │   └── img/
│   └── templates/               # Jinja2 templates
│       ├── base/
│       ├── auth/
│       ├── admin/
│       ├── service/
│       └── inventory/
├── migrations/                  # Database migration files
├── app.py                      # Application entry point
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
└── .gitignore                 # Git ignore file
```

## Database Schema

### Users
- `id`, `name`, `email`, `phone`, `password_hash`, `role`, `created_at`, `updated_at`

### ServiceRequest
- `id`, `client_id`, `category_id`, `equipment_name`, `serial_number`
- `fault_description`, `time_in`, `time_out`, `status`
- `digital_signature_in`, `digital_signature_out`, `service_agreement`
- `notes`, `created_at`, `updated_at`

### Inventory
- `id`, `service_request_id`, `equipment_name`, `serial_number`
- `status`, `created_at`, `updated_at`

### ServiceCategory
- `id`, `name`, `description`, `created_at`

## Installation & Setup

### 1. Clone and Setup Virtual Environment
```bash
cd /Users/macbook/Desktop/everything/fairgreen
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Environment Configuration
Copy `.env.example` to `.env` and configure:
```bash
# Flask Configuration
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-in-production

# Database Configuration
DATABASE_URL=sqlite:///fairgreen.db
# For production: mysql+pymysql://username:password@localhost/fairgreen_db

# Company Information
COMPANY_NAME=Fairgreen Limited (FGL)
COMPANY_PHONE=+233 302 904 649
COMPANY_EMAIL=info@fairgreenlimited.com
```

### 3. Database Initialization
```bash
export FLASK_APP=app.py
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
flask init-db
flask create-admin
```

### 4. Run the Application
```bash
# Development
flask run --port=5001 --host=0.0.0.0

# Or using Python directly
python app.py
```

Visit `http://localhost:5001` to access the application.

## Default Admin Credentials
- **Email**: admin@fairgreenlimited.com
- **Password**: admin123
- ⚠️ **Change these credentials in production!**

## API Endpoints

### Authentication
- `POST /auth/login` - User login
- `GET /auth/logout` - User logout
- `POST /auth/register` - User registration (Admin only)

### Service Management
- `GET /service/intake` - Device intake form
- `POST /service/intake` - Submit intake form
- `GET /service/collection` - Device collection form
- `POST /service/collection` - Submit collection form

### Admin Panel
- `GET /admin/dashboard` - Admin dashboard
- `GET /admin/users` - User management

### API (v1)
- `GET /api/v1/status` - API status check
- `GET /api/v1/requests` - List service requests
- `POST /api/v1/requests` - Create service request
- `PUT /api/v1/requests/<id>` - Update service request
- `DELETE /api/v1/requests/<id>` - Delete service request

## Completed Features ✅

1. **Project Setup & Environment** ✅
   - Virtual environment with all dependencies
   - Git repository with proper .gitignore
   - Environment variable configuration

2. **Database & Models** ✅
   - SQLAlchemy models with relationships
   - Database migration system
   - Default data seeding

3. **Flask Application Structure** ✅
   - Application factory pattern
   - Blueprint organization
   - Configuration management
   - Error handling

4. **Authentication System** ✅
   - User registration and login
   - Password hashing
   - Role-based access control
   - Session management with Flask-Login

5. **Frontend Foundation** ✅
   - Bootstrap 5 dark theme
   - Responsive navigation
   - Flash messaging system
   - Company branding

## Remaining Tasks 🚧

The following features are ready to be implemented with the current foundation:

1. **Service Request Workflows**
   - Device intake forms with signature capture
   - Device collection process
   - Status tracking and updates

2. **Inventory Management**
   - Equipment tracking interface
   - Search and filtering
   - Status visualization

3. **Admin Dashboard**
   - Analytics and reporting
   - Excel export functionality
   - User management interface

4. **API Enhancement**
   - RESTful endpoints completion
   - Authentication tokens
   - Rate limiting

5. **Security Hardening**
   - HTTPS enforcement
   - Advanced input validation
   - File upload security

6. **Testing & Documentation**
   - Unit and integration tests
   - API documentation
   - Deployment guides

## Development Commands

```bash
# Database operations
flask db migrate -m "Description"
flask db upgrade
flask db downgrade

# Create admin user
flask create-admin

# Initialize database
flask init-db

# Run development server
flask run --debug --port=5001
```

## Company Information

**Fairgreen Limited (FGL)**
- Phone: +233 302 904 649  
- Email: info@fairgreenlimited.com
- Professional Service Management Solutions

## License

Copyright © 2025 Fairgreen Limited (FGL). All rights reserved.

---

**Current Status**: Core authentication and application structure implemented. Ready for service workflow development.

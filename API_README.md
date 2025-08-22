# Fairgreen Service Management API

A RESTful API for Fairgreen Limited's device repair tracking system.

## Overview

The API provides programmatic access to all major system functionality including:
- JWT-based authentication
- Service request management (CRUD operations)
- Inventory tracking and status updates
- User management and role-based access control
- Real-time statistics and reporting

## Authentication

The API uses JWT (JSON Web Tokens) for authentication. All protected endpoints require a valid Bearer token.

### Getting Started

1. **Login to get tokens:**
```bash
curl -X POST http://localhost:5001/api/v1/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@fairgreenlimited.com","password":"admin123"}'
```

2. **Use the access token in subsequent requests:**
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  http://localhost:5001/api/v1/requests
```

## Endpoints

### Authentication
- `POST /api/v1/login` - Authenticate and get JWT tokens
- `POST /api/v1/refresh` - Refresh access token
- `GET /api/v1/me` - Get current user information
- `POST /api/v1/logout` - Logout (client should discard tokens)

### Service Requests
- `GET /api/v1/requests` - List service requests (with filtering and pagination)
- `POST /api/v1/requests` - Create new service request
- `GET /api/v1/requests/{id}` - Get specific service request
- `PUT /api/v1/requests/{id}` - Update service request
- `PUT /api/v1/requests/{id}/status` - Update service request status
- `DELETE /api/v1/requests/{id}` - Delete service request (Admin only)

### Inventory
- `GET /api/v1/inventory` - List inventory items (with filtering and pagination)
- `GET /api/v1/inventory/{id}` - Get specific inventory item
- `PUT /api/v1/inventory/{id}` - Update inventory item (Admin only)
- `PUT /api/v1/inventory/{id}/status` - Update inventory status
- `DELETE /api/v1/inventory/{id}` - Delete inventory item (Admin only)
- `GET /api/v1/inventory/stats` - Get inventory statistics

### Documentation
- `GET /api/v1/docs` - Get comprehensive API documentation

## Example Usage

### Create a Service Request

```bash
curl -X POST http://localhost:5001/api/v1/requests \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "client_name": "John Doe",
    "client_email": "john@example.com", 
    "client_phone": "0551234567",
    "equipment_name": "Dell Laptop",
    "serial_number": "DL123456789",
    "fault_description": "Screen flickering and random shutdowns",
    "service_agreement": true,
    "category_id": 1
  }'
```

### Update Service Status

```bash
curl -X PUT http://localhost:5001/api/v1/requests/1/status \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status": "In Progress"}'
```

### List Inventory with Filtering

```bash
# Get all inventory items
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:5001/api/v1/inventory

# Filter by status
curl -H "Authorization: Bearer YOUR_TOKEN" \
  "http://localhost:5001/api/v1/inventory?status=Under Repair"

# Search inventory
curl -H "Authorization: Bearer YOUR_TOKEN" \
  "http://localhost:5001/api/v1/inventory?search=Dell"
```

## Rate Limits

- **Default:** 200 requests per day, 50 per hour
- **Login:** 5 requests per minute
- **Create/Update operations:** 20-30 requests per minute
- **Read operations:** 60 requests per minute

## Error Responses

All error responses follow this format:
```json
{
  "error": "Error Type",
  "message": "Detailed error message", 
  "status_code": 400
}
```

Common status codes:
- `400` - Bad Request (invalid data)
- `401` - Unauthorized (authentication required)
- `403` - Forbidden (insufficient permissions)
- `404` - Not Found (resource doesn't exist)
- `422` - Validation Error (data validation failed)
- `500` - Internal Server Error

## Data Models

### ServiceRequest
```json
{
  "id": 1,
  "client_id": 2,
  "category_id": 1,
  "equipment_name": "Dell Laptop",
  "serial_number": "DL123456789",
  "fault_description": "Screen flickering",
  "time_in": "2025-08-21T12:07:59.872114",
  "time_out": null,
  "status": "ServiceStatus.PENDING",
  "digital_signature_in": null,
  "digital_signature_out": null,
  "service_agreement": true,
  "notes": null,
  "created_at": "2025-08-21T12:07:59.872119",
  "updated_at": "2025-08-21T12:07:59.872120",
  "client": {
    "id": 2,
    "name": "John Doe",
    "role": "UserRole.CLIENT"
  },
  "category": {
    "id": 1,
    "name": "Networking",
    "description": "Network equipment and connectivity services"
  }
}
```

### Inventory
```json
{
  "id": 1,
  "service_request_id": 1,
  "equipment_name": "Dell Laptop",
  "serial_number": "DL123456789",
  "status": "InventoryStatus.UNDER_REPAIR",
  "created_at": "2025-08-21T12:07:59.875539",
  "updated_at": "2025-08-21T12:07:59.875545",
  "service_request": {
    "id": 1,
    "equipment_name": "Dell Laptop",
    "status": "ServiceStatus.PENDING"
  }
}
```

## Testing

Use the included test script to verify API functionality:

```bash
# Start the Flask app
FLASK_APP=fairgreen python -m flask run --port 5001

# Run API tests (in another terminal)
python test_api.py
```

## Role-Based Access Control

- **Admin:** Full access to all endpoints
- **Officer:** Can create/view/update service requests and inventory (limited)
- **Client:** No API access (web interface only)

## Production Considerations

- Implement token blacklisting for logout functionality
- Configure external storage backend for rate limiting (Redis recommended)
- Set up HTTPS for all API communications
- Implement comprehensive logging and monitoring
- Add API versioning strategy for future updates
- Consider implementing API key authentication for server-to-server communications

## Integration Examples

The API is designed to integrate with:
- Mobile applications for field technicians
- Third-party inventory management systems
- Customer portal websites
- Reporting and analytics tools
- Notification systems

## Support

For API support and questions, contact the development team or refer to the main application documentation.

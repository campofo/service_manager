"""API documentation endpoint."""

from flask import jsonify

from . import bp


@bp.route('/docs', methods=['GET'])
def api_docs():
    """Get API documentation."""
    
    documentation = {
        "api_version": "v1",
        "title": "Fairgreen Service Management API",
        "description": "RESTful API for Fairgreen Limited device repair tracking system",
        "base_url": "/api/v1",
        "authentication": {
            "type": "JWT Bearer Token",
            "description": "Include 'Authorization: Bearer <token>' header in requests",
            "login_endpoint": "/api/v1/login"
        },
        "rate_limits": {
            "default": "200 requests per day, 50 per hour",
            "login": "5 requests per minute",
            "create/update": "20-30 requests per minute",
            "read": "60 requests per minute"
        },
        "endpoints": {
            "authentication": {
                "POST /login": {
                    "description": "Authenticate user and get JWT tokens",
                    "parameters": {
                        "email": "string (required)",
                        "password": "string (required, min 6 chars)"
                    },
                    "response": {
                        "access_token": "string",
                        "refresh_token": "string", 
                        "expires_in": "integer (seconds)",
                        "token_type": "string"
                    }
                },
                "POST /refresh": {
                    "description": "Refresh access token using refresh token",
                    "auth_required": "refresh_token",
                    "response": {
                        "access_token": "string",
                        "expires_in": "integer (seconds)",
                        "token_type": "string"
                    }
                },
                "GET /me": {
                    "description": "Get current user information",
                    "auth_required": "access_token",
                    "response": "User object"
                },
                "POST /logout": {
                    "description": "Logout (invalidate token)",
                    "auth_required": "access_token",
                    "response": {
                        "message": "string"
                    }
                }
            },
            "service_requests": {
                "GET /requests": {
                    "description": "Get paginated list of service requests",
                    "auth_required": "Officer or Admin",
                    "parameters": {
                        "page": "integer (optional, default 1)",
                        "per_page": "integer (optional, default 25, max 100)",
                        "status": "string (optional filter)",
                        "search": "string (optional, searches multiple fields)",
                        "date_from": "date (optional, ISO format)",
                        "date_to": "date (optional, ISO format)"
                    },
                    "response": "Paginated ServiceRequest objects"
                },
                "POST /requests": {
                    "description": "Create new service request",
                    "auth_required": "Officer or Admin",
                    "parameters": {
                        "client_name": "string (required)",
                        "client_phone": "string (required)",
                        "client_email": "string (optional)",
                        "equipment_type": "string (required)",
                        "equipment_brand": "string (optional)",
                        "equipment_model": "string (optional)", 
                        "equipment_serial": "string (optional)",
                        "problem_description": "string (required)",
                        "service_agreement": "boolean (required)",
                        "category_id": "integer (required)"
                    },
                    "response": "Created ServiceRequest object"
                },
                "GET /requests/{id}": {
                    "description": "Get specific service request",
                    "auth_required": "Officer (own) or Admin",
                    "response": "ServiceRequest object"
                },
                "PUT /requests/{id}": {
                    "description": "Update service request",
                    "auth_required": "Officer (own) or Admin",
                    "parameters": "Same as POST (partial updates allowed)",
                    "response": "Updated ServiceRequest object"
                },
                "PUT /requests/{id}/status": {
                    "description": "Update service request status",
                    "auth_required": "Officer (own) or Admin",
                    "parameters": {
                        "status": "string (required: Pending, In Progress, Completed, Cancelled)"
                    },
                    "response": "Updated ServiceRequest object"
                },
                "DELETE /requests/{id}": {
                    "description": "Delete service request",
                    "auth_required": "Admin only",
                    "response": {
                        "message": "string"
                    }
                }
            },
            "inventory": {
                "GET /inventory": {
                    "description": "Get paginated list of inventory items",
                    "auth_required": "Officer or Admin",
                    "parameters": {
                        "page": "integer (optional, default 1)",
                        "per_page": "integer (optional, default 25, max 100)",
                        "status": "string (optional filter)",
                        "equipment_type": "string (optional filter)",
                        "location": "string (optional filter)",
                        "search": "string (optional, searches multiple fields)",
                        "date_from": "date (optional, ISO format)",
                        "date_to": "date (optional, ISO format)"
                    },
                    "response": "Paginated Inventory objects"
                },
                "GET /inventory/{id}": {
                    "description": "Get specific inventory item",
                    "auth_required": "Officer or Admin",
                    "response": "Inventory object"
                },
                "PUT /inventory/{id}": {
                    "description": "Update inventory item",
                    "auth_required": "Admin only",
                    "parameters": {
                        "equipment_type": "string (optional)",
                        "equipment_brand": "string (optional)",
                        "equipment_model": "string (optional)",
                        "equipment_serial": "string (optional)",
                        "location": "string (optional)",
                        "notes": "string (optional)"
                    },
                    "response": "Updated Inventory object"
                },
                "PUT /inventory/{id}/status": {
                    "description": "Update inventory item status",
                    "auth_required": "Officer or Admin",
                    "parameters": {
                        "status": "string (required: Under Repair, Returned)"
                    },
                    "response": "Updated Inventory object"
                },
                "DELETE /inventory/{id}": {
                    "description": "Delete inventory item",
                    "auth_required": "Admin only",
                    "response": {
                        "message": "string"
                    }
                },
                "GET /inventory/stats": {
                    "description": "Get inventory statistics",
                    "auth_required": "Officer or Admin",
                    "response": {
                        "total_items": "integer",
                        "status_breakdown": "object",
                        "equipment_types": "array of objects"
                    }
                }
            }
        },
        "data_models": {
            "User": {
                "id": "integer",
                "name": "string",
                "email": "string",
                "phone": "string",
                "role": "string (Admin, Officer)",
                "created_at": "datetime"
            },
            "ServiceRequest": {
                "id": "integer",
                "client_name": "string",
                "client_phone": "string",
                "client_email": "string",
                "equipment_type": "string",
                "equipment_brand": "string",
                "equipment_model": "string",
                "equipment_serial": "string",
                "problem_description": "string",
                "service_agreement": "boolean",
                "digital_signature_in": "string (filename)",
                "digital_signature_out": "string (filename)",
                "status": "string (Pending, In Progress, Completed, Cancelled)",
                "time_in": "datetime",
                "time_out": "datetime",
                "officer_id": "integer",
                "category_id": "integer",
                "officer": "User object (nested)",
                "category": "ServiceCategory object (nested)"
            },
            "Inventory": {
                "id": "integer",
                "equipment_type": "string",
                "equipment_brand": "string",
                "equipment_model": "string",
                "equipment_serial": "string",
                "status": "string (Under Repair, Returned)",
                "location": "string",
                "notes": "string",
                "date_received": "datetime",
                "date_returned": "datetime",
                "service_request_id": "integer",
                "service_request": "ServiceRequest object (nested)"
            }
        },
        "error_responses": {
            "400": "Bad Request - Invalid request data",
            "401": "Unauthorized - Authentication required or invalid",
            "403": "Forbidden - Insufficient permissions",
            "404": "Not Found - Resource does not exist",
            "422": "Validation Error - Request data validation failed",
            "500": "Internal Server Error - Server error occurred"
        }
    }
    
    return jsonify(documentation), 200

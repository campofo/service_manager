"""Marshmallow schemas for API serialization."""

from marshmallow import Schema, fields, post_load, validate
from datetime import datetime


class UserSchema(Schema):
    """Schema for User model serialization."""
    
    id = fields.Integer(dump_only=True)
    name = fields.String(required=True, validate=validate.Length(min=2, max=100))
    email = fields.Email(required=True)
    phone = fields.String(validate=validate.Length(max=20))
    role = fields.String(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    
    class Meta:
        ordered = True


class ServiceCategorySchema(Schema):
    """Schema for ServiceCategory model serialization."""
    
    id = fields.Integer(dump_only=True)
    name = fields.String(required=True)
    description = fields.String()
    
    class Meta:
        ordered = True


class ServiceRequestCreateSchema(Schema):
    """Schema for creating service requests via API."""
    
    # Client information
    client_name = fields.String(required=True, validate=validate.Length(min=2, max=100))
    client_email = fields.Email(required=True)
    client_phone = fields.String(required=True, validate=validate.Length(min=10, max=20))
    
    # Equipment details
    equipment_name = fields.String(required=True, validate=validate.Length(min=2, max=200))
    serial_number = fields.String(required=True, validate=validate.Length(min=3, max=100))
    fault_description = fields.String(required=True, validate=validate.Length(min=10, max=1000))
    
    # Service details
    category_id = fields.Integer()
    service_agreement = fields.Boolean(required=True)
    notes = fields.String(validate=validate.Length(max=1000))
    
    class Meta:
        ordered = True


class ServiceRequestSchema(Schema):
    """Schema for ServiceRequest model serialization."""
    
    id = fields.Integer(dump_only=True)
    client_id = fields.Integer(dump_only=True)
    category_id = fields.Integer()
    
    # Equipment details
    equipment_name = fields.String(required=True, validate=validate.Length(min=2, max=200))
    serial_number = fields.String(required=True, validate=validate.Length(min=3, max=100))
    fault_description = fields.String(required=True, validate=validate.Length(min=10, max=1000))
    
    # Timing
    time_in = fields.DateTime(dump_only=True)
    time_out = fields.DateTime(dump_only=True)
    
    # Status
    status = fields.String(dump_only=True)
    
    # Digital signatures
    digital_signature_in = fields.String(dump_only=True)
    digital_signature_out = fields.String(dump_only=True)
    
    # Service agreement
    service_agreement = fields.Boolean(required=True)
    
    # Additional notes
    notes = fields.String(validate=validate.Length(max=1000))
    
    # Timestamps
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    # Nested fields for related objects
    client = fields.Nested(UserSchema, dump_only=True, exclude=['email', 'phone'])
    category = fields.Nested(ServiceCategorySchema, dump_only=True)
    
    class Meta:
        ordered = True


class InventorySchema(Schema):
    """Schema for Inventory model serialization."""
    
    id = fields.Integer(dump_only=True)
    service_request_id = fields.Integer(dump_only=True)
    
    # Equipment details
    equipment_name = fields.String(required=True, validate=validate.Length(min=2, max=200))
    serial_number = fields.String(required=True, validate=validate.Length(min=3, max=100))
    
    # Status
    status = fields.String(dump_only=True)
    
    # Timestamps
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    # Nested field for related service request
    service_request = fields.Nested(ServiceRequestSchema, dump_only=True, 
                                   exclude=['digital_signature_in', 'digital_signature_out'])
    
    class Meta:
        ordered = True


class TokenSchema(Schema):
    """Schema for JWT token response."""
    
    access_token = fields.String(required=True)
    refresh_token = fields.String(required=True)
    expires_in = fields.Integer(required=True)
    token_type = fields.String(default='Bearer')
    
    class Meta:
        ordered = True


class LoginSchema(Schema):
    """Schema for login request."""
    
    email = fields.Email(required=True)
    password = fields.String(required=True, validate=validate.Length(min=6))
    
    class Meta:
        ordered = True


class ErrorSchema(Schema):
    """Schema for error responses."""
    
    error = fields.String(required=True)
    message = fields.String(required=True)
    status_code = fields.Integer(required=True)
    
    class Meta:
        ordered = True


class PaginationMetaSchema(Schema):
    """Schema for pagination metadata."""
    
    page = fields.Integer(required=True)
    per_page = fields.Integer(required=True)
    total = fields.Integer(required=True)
    pages = fields.Integer(required=True)
    has_prev = fields.Boolean(required=True)
    has_next = fields.Boolean(required=True)
    prev_num = fields.Integer(allow_none=True)
    next_num = fields.Integer(allow_none=True)
    
    class Meta:
        ordered = True


class PaginatedResponseSchema(Schema):
    """Schema for paginated API responses."""
    
    data = fields.List(fields.Raw(), required=True)
    meta = fields.Nested(PaginationMetaSchema, required=True)
    
    class Meta:
        ordered = True

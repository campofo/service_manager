"""API endpoints for service requests."""

from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import or_, and_

from . import bp
from .errors import bad_request, not_found, forbidden
from .schemas import ServiceRequestSchema, ServiceRequestCreateSchema, PaginatedResponseSchema
from .utils import (
    require_roles, 
    admin_required, 
    officer_or_admin_required, 
    get_current_user,
    parse_pagination_params,
    format_pagination_meta
)
from ..models import ServiceRequest, ServiceStatus, User, UserRole, Inventory, InventoryStatus
from ..extensions import db, limiter


@bp.route('/requests', methods=['GET'])
@jwt_required()
@officer_or_admin_required
@limiter.limit("60 per minute")
def get_service_requests():
    """Get paginated list of service requests with optional filtering."""
    
    # Parse pagination parameters
    page, per_page = parse_pagination_params(request)
    
    # Build base query
    query = ServiceRequest.query
    
    # Apply filters
    status = request.args.get('status')
    if status:
        query = query.filter(ServiceRequest.status == status)
    
    search = request.args.get('search')
    if search:
        search_term = f'%{search}%'
        query = query.join(User).filter(
            or_(
                User.name.ilike(search_term),
                User.phone.ilike(search_term),
                User.email.ilike(search_term),
                ServiceRequest.serial_number.ilike(search_term),
                ServiceRequest.equipment_name.ilike(search_term)
            )
        )
    
    # Apply date range filter
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    if date_from:
        query = query.filter(ServiceRequest.time_in >= date_from)
    if date_to:
        query = query.filter(ServiceRequest.time_in <= date_to)
    
    # Get current user for role-based filtering
    current_user = get_current_user()
    
    # Officers can see all requests (no restriction for now since officer_id doesn't exist in current model)
    # In future, you could add officer_id field to ServiceRequest model
    
    # Order by most recent first
    query = query.order_by(ServiceRequest.time_in.desc())
    
    # Execute paginated query
    pagination = query.paginate(
        page=page, 
        per_page=per_page, 
        error_out=False
    )
    
    # Serialize results
    schema = ServiceRequestSchema(many=True)
    data = schema.dump(pagination.items)
    
    # Format response
    response_data = {
        'data': data,
        'meta': format_pagination_meta(pagination)
    }
    
    response_schema = PaginatedResponseSchema()
    return jsonify(response_schema.dump(response_data)), 200


@bp.route('/requests/<int:request_id>', methods=['GET'])
@jwt_required()
@officer_or_admin_required
def get_service_request(request_id):
    """Get a specific service request by ID."""
    
    service_request = ServiceRequest.query.get(request_id)
    if not service_request:
        return not_found('Service request not found')
    
    # No specific permission check needed for viewing requests in current model
    # Officers can view all requests
    
    schema = ServiceRequestSchema()
    return jsonify(schema.dump(service_request)), 200


@bp.route('/requests', methods=['POST'])
@jwt_required()
@officer_or_admin_required
@limiter.limit("20 per minute")
def create_service_request():
    """Create a new service request."""
    
    # Parse and validate request data
    schema = ServiceRequestCreateSchema()
    try:
        data = schema.load(request.get_json() or {})
    except Exception as e:
        return bad_request(f"Invalid request data: {str(e)}")
    
    try:
        # Find or create client user
        client = User.query.filter_by(email=data['client_email'].lower()).first()
        if not client:
            # Create new client user
            client = User(
                name=data['client_name'],
                email=data['client_email'].lower(),
                phone=data['client_phone'],
                role=UserRole.CLIENT
            )
            # Set a temporary password
            client.set_password('temporary123')
            db.session.add(client)
            db.session.flush()  # Get the client ID
        
        # Create service request
        service_request = ServiceRequest(
            client_id=client.id,
            category_id=data.get('category_id'),
            equipment_name=data['equipment_name'],
            serial_number=data['serial_number'],
            fault_description=data['fault_description'],
            service_agreement=data['service_agreement'],
            notes=data.get('notes')
        )
        
        db.session.add(service_request)
        db.session.flush()  # Get the ID
        
        # Create corresponding inventory item
        inventory_item = Inventory(
            service_request_id=service_request.id,
            equipment_name=data['equipment_name'],
            serial_number=data['serial_number'],
            status=InventoryStatus.UNDER_REPAIR
        )
        
        db.session.add(inventory_item)
        db.session.commit()
        
        # Return created request
        response_schema = ServiceRequestSchema()
        return jsonify(response_schema.dump(service_request)), 201
        
    except Exception as e:
        db.session.rollback()
        return bad_request(f"Error creating service request: {str(e)}")


@bp.route('/requests/<int:request_id>', methods=['PUT'])
@jwt_required()
@officer_or_admin_required
@limiter.limit("20 per minute")
def update_service_request(request_id):
    """Update a service request."""
    
    service_request = ServiceRequest.query.get(request_id)
    if not service_request:
        return not_found('Service request not found')
    
    # Parse and validate request data
    schema = ServiceRequestSchema(partial=True)
    try:
        data = schema.load(request.get_json() or {})
    except Exception as e:
        return bad_request(f"Invalid request data: {str(e)}")
    
    try:
        # Update allowed fields
        updatable_fields = [
            'equipment_name', 'serial_number', 'fault_description',
            'category_id', 'notes'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(service_request, field, data[field])
        
        db.session.commit()
        
        # Return updated request
        response_schema = ServiceRequestSchema()
        return jsonify(response_schema.dump(service_request)), 200
        
    except Exception as e:
        db.session.rollback()
        return bad_request(f"Error updating service request: {str(e)}")


@bp.route('/requests/<int:request_id>/status', methods=['PUT'])
@jwt_required()
@officer_or_admin_required
@limiter.limit("30 per minute")
def update_service_request_status(request_id):
    """Update service request status."""
    
    service_request = ServiceRequest.query.get(request_id)
    if not service_request:
        return not_found('Service request not found')
    
    # Check permissions - officers can only update their own requests
    current_user = get_current_user()
    if current_user.role == UserRole.OFFICER and service_request.officer_id != current_user.id:
        return forbidden('You can only update your own service requests')
    
    # Parse request data
    data = request.get_json() or {}
    new_status = data.get('status')
    
    if not new_status:
        return bad_request('Status is required')
    
    # Validate status
    try:
        status_enum = ServiceStatus(new_status)
    except ValueError:
        return bad_request(f"Invalid status: {new_status}")
    
    try:
        # Update status
        service_request.status = status_enum
        
        # If completing the request, update inventory status
        if status_enum == ServiceStatus.COMPLETED:
            inventory_item = Inventory.query.filter_by(
                service_request_id=service_request.id
            ).first()
            
            if inventory_item:
                inventory_item.status = InventoryStatus.RETURNED
        
        db.session.commit()
        
        # Return updated request
        schema = ServiceRequestSchema()
        return jsonify(schema.dump(service_request)), 200
        
    except Exception as e:
        db.session.rollback()
        return bad_request(f"Error updating status: {str(e)}")


@bp.route('/requests/<int:request_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_service_request(request_id):
    """Delete a service request (Admin only)."""
    
    service_request = ServiceRequest.query.get(request_id)
    if not service_request:
        return not_found('Service request not found')
    
    try:
        # Delete associated inventory item
        inventory_item = Inventory.query.filter_by(
            service_request_id=service_request.id
        ).first()
        
        if inventory_item:
            db.session.delete(inventory_item)
        
        # Delete service request
        db.session.delete(service_request)
        db.session.commit()
        
        return jsonify({'message': 'Service request deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return bad_request(f"Error deleting service request: {str(e)}")

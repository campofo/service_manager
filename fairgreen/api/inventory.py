"""API endpoints for inventory management."""

from flask import request, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy import or_, and_

from . import bp
from .errors import bad_request, not_found, forbidden
from .schemas import InventorySchema, PaginatedResponseSchema
from .utils import (
    admin_required, 
    officer_or_admin_required, 
    get_current_user,
    parse_pagination_params,
    format_pagination_meta
)
from ..models import Inventory, InventoryStatus, UserRole
from ..extensions import db, limiter


@bp.route('/inventory', methods=['GET'])
@jwt_required()
@officer_or_admin_required
@limiter.limit("60 per minute")
def get_inventory():
    """Get paginated list of inventory items with optional filtering."""
    
    # Parse pagination parameters
    page, per_page = parse_pagination_params(request)
    
    # Build base query
    query = Inventory.query
    
    # Apply filters
    status = request.args.get('status')
    if status:
        query = query.filter(Inventory.status == status)
    
    search = request.args.get('search')
    if search:
        search_term = f'%{search}%'
        query = query.filter(
            or_(
                Inventory.equipment_name.ilike(search_term),
                Inventory.serial_number.ilike(search_term)
            )
        )
    
    # Apply date range filter
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    if date_from:
        query = query.filter(Inventory.created_at >= date_from)
    if date_to:
        query = query.filter(Inventory.created_at <= date_to)
    
    # Order by most recent first
    query = query.order_by(Inventory.created_at.desc())
    
    # Execute paginated query
    pagination = query.paginate(
        page=page, 
        per_page=per_page, 
        error_out=False
    )
    
    # Serialize results
    schema = InventorySchema(many=True)
    data = schema.dump(pagination.items)
    
    # Format response
    response_data = {
        'data': data,
        'meta': format_pagination_meta(pagination)
    }
    
    response_schema = PaginatedResponseSchema()
    return jsonify(response_schema.dump(response_data)), 200


@bp.route('/inventory/<int:item_id>', methods=['GET'])
@jwt_required()
@officer_or_admin_required
def get_inventory_item(item_id):
    """Get a specific inventory item by ID."""
    
    inventory_item = Inventory.query.get(item_id)
    if not inventory_item:
        return not_found('Inventory item not found')
    
    schema = InventorySchema()
    return jsonify(schema.dump(inventory_item)), 200


@bp.route('/inventory/<int:item_id>', methods=['PUT'])
@jwt_required()
@admin_required
@limiter.limit("30 per minute")
def update_inventory_item(item_id):
    """Update an inventory item (Admin only)."""
    
    inventory_item = Inventory.query.get(item_id)
    if not inventory_item:
        return not_found('Inventory item not found')
    
    # Parse and validate request data
    schema = InventorySchema(partial=True)
    try:
        data = schema.load(request.get_json() or {})
    except Exception as e:
        return bad_request(f"Invalid request data: {str(e)}")
    
    try:
        # Update allowed fields
        updatable_fields = [
            'equipment_name', 'serial_number'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(inventory_item, field, data[field])
        
        db.session.commit()
        
        # Return updated item
        response_schema = InventorySchema()
        return jsonify(response_schema.dump(inventory_item)), 200
        
    except Exception as e:
        db.session.rollback()
        return bad_request(f"Error updating inventory item: {str(e)}")


@bp.route('/inventory/<int:item_id>/status', methods=['PUT'])
@jwt_required()
@officer_or_admin_required
@limiter.limit("30 per minute")
def update_inventory_status(item_id):
    """Update inventory item status."""
    
    inventory_item = Inventory.query.get(item_id)
    if not inventory_item:
        return not_found('Inventory item not found')
    
    # Parse request data
    data = request.get_json() or {}
    new_status = data.get('status')
    
    if not new_status:
        return bad_request('Status is required')
    
    # Validate status
    try:
        status_enum = InventoryStatus(new_status)
    except ValueError:
        return bad_request(f"Invalid status: {new_status}")
    
    try:
        # Update status
        inventory_item.status = status_enum
        
        # Status updated, no additional timestamp handling needed in current model
        
        db.session.commit()
        
        # Return updated item
        schema = InventorySchema()
        return jsonify(schema.dump(inventory_item)), 200
        
    except Exception as e:
        db.session.rollback()
        return bad_request(f"Error updating status: {str(e)}")


@bp.route('/inventory/<int:item_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_inventory_item(item_id):
    """Delete an inventory item (Admin only)."""
    
    inventory_item = Inventory.query.get(item_id)
    if not inventory_item:
        return not_found('Inventory item not found')
    
    # Check if item is linked to an active service request
    if inventory_item.service_request_id:
        service_request = inventory_item.service_request
        if service_request and service_request.status != 'Completed':
            return bad_request('Cannot delete inventory item linked to active service request')
    
    try:
        db.session.delete(inventory_item)
        db.session.commit()
        
        return jsonify({'message': 'Inventory item deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return bad_request(f"Error deleting inventory item: {str(e)}")


@bp.route('/inventory/stats', methods=['GET'])
@jwt_required()
@officer_or_admin_required
def get_inventory_stats():
    """Get inventory statistics."""
    
    try:
        # Total counts by status
        total_items = Inventory.query.count()
        under_repair = Inventory.query.filter_by(status=InventoryStatus.UNDER_REPAIR).count()
        returned = Inventory.query.filter_by(status=InventoryStatus.RETURNED).count()
        
        # Equipment type breakdown
        equipment_types = db.session.query(
            Inventory.equipment_name,
            db.func.count(Inventory.id).label('count')
        ).group_by(Inventory.equipment_name).all()
        
        equipment_stats = [
            {'type': eq_type, 'count': count} 
            for eq_type, count in equipment_types
        ]
        
        stats = {
            'total_items': total_items,
            'status_breakdown': {
                'under_repair': under_repair,
                'returned': returned
            },
            'equipment_types': equipment_stats
        }
        
        return jsonify(stats), 200
        
    except Exception as e:
        return bad_request(f"Error retrieving stats: {str(e)}")

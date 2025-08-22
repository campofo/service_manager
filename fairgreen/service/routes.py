"""Service routes for intake and collection workflows."""

import base64
import os
from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from ..extensions import db
from ..models import ServiceRequest, Inventory, User, UserRole, ServiceCategory, ServiceStatus, InventoryStatus
from ..auth.utils import staff_required, admin_required
from .forms import DeviceIntakeForm, DeviceSearchForm, DeviceCollectionForm, ServiceRequestStatusForm
from . import bp


@bp.route('/intake', methods=['GET', 'POST'])
@staff_required
def intake():
    """Device intake form for logging new service requests."""
    form = DeviceIntakeForm()
    
    if form.validate_on_submit():
        # Find or create client user
        client = User.query.filter_by(email=form.client_email.data.lower()).first()
        if not client:
            # Create new client user
            client = User(
                name=form.client_name.data,
                email=form.client_email.data.lower(),
                phone=form.client_phone.data,
                role=UserRole.CLIENT
            )
            # Set a temporary password (client can change it later)
            client.set_password('temporary123')
            db.session.add(client)
            db.session.flush()  # Get the client ID
        
        # Create service request
        service_request = ServiceRequest(
            client_id=client.id,
            category_id=form.service_category.data if form.service_category.data else None,
            equipment_name=form.equipment_name.data,
            serial_number=form.serial_number.data,
            fault_description=form.fault_description.data,
            time_in=form.time_in.data,
            status=ServiceStatus.PENDING,
            digital_signature_in=form.digital_signature_in.data,
            service_agreement=form.service_agreement.data,
            notes=form.notes.data
        )
        db.session.add(service_request)
        db.session.flush()  # Get the service request ID
        
        # Create inventory entry
        inventory_item = Inventory(
            service_request_id=service_request.id,
            equipment_name=form.equipment_name.data,
            serial_number=form.serial_number.data,
            status=InventoryStatus.UNDER_REPAIR
        )
        db.session.add(inventory_item)
        
        # Save signature file if provided
        if form.digital_signature_in.data:
            signature_filename = f"signature_in_{service_request.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            signature_path = save_signature(form.digital_signature_in.data, signature_filename)
            if signature_path:
                service_request.digital_signature_in = signature_path
        
        db.session.commit()
        
        flash(f'Service request #{service_request.id} created successfully for {client.name}!', 'success')
        return redirect(url_for('service.intake'))
    
    return render_template('service/intake.html', title='Device Intake', form=form)


@bp.route('/collection', methods=['GET', 'POST'])
@staff_required
def collection():
    """Device collection search and process."""
    search_form = DeviceSearchForm()
    search_results = []
    
    if search_form.validate_on_submit():
        search_query = search_form.search_query.data.strip()
        search_type = search_form.search_type.data
        
        # Build query based on search type
        query = ServiceRequest.query.join(User).filter(
            ServiceRequest.status.in_([ServiceStatus.PENDING, ServiceStatus.IN_PROGRESS])
        )
        
        if search_type == 'phone' or search_type == 'all':
            query = query.filter(User.phone.contains(search_query))
        elif search_type == 'email' or search_type == 'all':
            if search_type == 'all':
                query = query.union(
                    ServiceRequest.query.join(User).filter(
                        ServiceRequest.status.in_([ServiceStatus.PENDING, ServiceStatus.IN_PROGRESS]),
                        User.email.contains(search_query)
                    )
                )
            else:
                query = query.filter(User.email.contains(search_query))
        elif search_type == 'serial' or search_type == 'all':
            if search_type == 'all':
                query = query.union(
                    ServiceRequest.query.join(User).filter(
                        ServiceRequest.status.in_([ServiceStatus.PENDING, ServiceStatus.IN_PROGRESS]),
                        ServiceRequest.serial_number.contains(search_query)
                    )
                )
            else:
                query = query.filter(ServiceRequest.serial_number.contains(search_query))
        
        search_results = query.order_by(ServiceRequest.created_at.desc()).all()
        
        if not search_results:
            flash('No pending service requests found for the search criteria.', 'info')
    
    return render_template('service/collection.html', 
                         title='Device Collection', 
                         search_form=search_form, 
                         search_results=search_results)


@bp.route('/collection/<int:request_id>', methods=['GET', 'POST'])
@staff_required
def complete_collection(request_id):
    """Complete device collection for a specific service request."""
    service_request = ServiceRequest.query.get_or_404(request_id)
    
    # Check if request is already completed
    if service_request.status == ServiceStatus.COMPLETED:
        flash('This service request has already been completed.', 'warning')
        return redirect(url_for('service.collection'))
    
    form = DeviceCollectionForm()
    form.service_request_id.data = request_id
    
    if form.validate_on_submit():
        # Update service request
        service_request.time_out = form.time_out.data
        service_request.status = ServiceStatus.COMPLETED
        service_request.digital_signature_out = form.digital_signature_out.data
        
        # Add collection notes to existing notes
        if form.collection_notes.data:
            existing_notes = service_request.notes or ''
            service_request.notes = f"{existing_notes}\n\nCollection Notes: {form.collection_notes.data}".strip()
        
        # Update inventory status
        inventory_item = Inventory.query.filter_by(service_request_id=request_id).first()
        if inventory_item:
            inventory_item.status = InventoryStatus.RETURNED
        
        # Save signature file if provided
        if form.digital_signature_out.data:
            signature_filename = f"signature_out_{service_request.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            signature_path = save_signature(form.digital_signature_out.data, signature_filename)
            if signature_path:
                service_request.digital_signature_out = signature_path
        
        db.session.commit()
        
        flash(f'Service request #{service_request.id} completed successfully! Device returned to {service_request.client.name}.', 'success')
        return redirect(url_for('service.collection'))
    
    return render_template('service/complete_collection.html', 
                         title=f'Complete Collection - #{service_request.id}', 
                         form=form, 
                         service_request=service_request)


@bp.route('/requests')
@staff_required
def list_requests():
    """List all service requests with pagination and filtering."""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', 'all')
    search = request.args.get('search', '')
    
    # Build query
    query = ServiceRequest.query.join(User)
    
    # Apply status filter
    if status_filter != 'all':
        if status_filter == 'pending':
            query = query.filter(ServiceRequest.status == ServiceStatus.PENDING)
        elif status_filter == 'in_progress':
            query = query.filter(ServiceRequest.status == ServiceStatus.IN_PROGRESS)
        elif status_filter == 'completed':
            query = query.filter(ServiceRequest.status == ServiceStatus.COMPLETED)
    
    # Apply search filter
    if search:
        query = query.filter(
            db.or_(
                User.name.contains(search),
                User.phone.contains(search),
                User.email.contains(search),
                ServiceRequest.equipment_name.contains(search),
                ServiceRequest.serial_number.contains(search)
            )
        )
    
    # Paginate results
    requests = query.order_by(ServiceRequest.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('service/requests.html', 
                         title='Service Requests', 
                         requests=requests, 
                         status_filter=status_filter, 
                         search=search)


@bp.route('/requests/<int:request_id>')
@staff_required
def view_request(request_id):
    """View detailed service request information."""
    service_request = ServiceRequest.query.get_or_404(request_id)
    inventory_item = Inventory.query.filter_by(service_request_id=request_id).first()
    
    return render_template('service/view_request.html', 
                         title=f'Service Request #{request_id}', 
                         service_request=service_request, 
                         inventory_item=inventory_item)


@bp.route('/requests/<int:request_id>/update-status', methods=['POST'])
@staff_required
def update_request_status(request_id):
    """Update service request status (AJAX endpoint)."""
    service_request = ServiceRequest.query.get_or_404(request_id)
    
    new_status = request.json.get('status')
    notes = request.json.get('notes', '')
    
    # Validate status
    valid_statuses = ['Pending', 'In Progress', 'Completed']
    if new_status not in valid_statuses:
        return jsonify({'success': False, 'message': 'Invalid status'}), 400
    
    # Convert string to enum
    if new_status == 'Pending':
        service_request.status = ServiceStatus.PENDING
    elif new_status == 'In Progress':
        service_request.status = ServiceStatus.IN_PROGRESS
    elif new_status == 'Completed':
        service_request.status = ServiceStatus.COMPLETED
        if not service_request.time_out:
            service_request.time_out = datetime.utcnow()
    
    # Update notes if provided
    if notes:
        existing_notes = service_request.notes or ''
        service_request.notes = f"{existing_notes}\n\nStatus Update ({datetime.now().strftime('%Y-%m-%d %H:%M')}): {notes}".strip()
    
    # Update inventory status if completing
    if new_status == 'Completed':
        inventory_item = Inventory.query.filter_by(service_request_id=request_id).first()
        if inventory_item and inventory_item.status != InventoryStatus.RETURNED:
            inventory_item.status = InventoryStatus.RETURNED
    
    db.session.commit()
    
    return jsonify({
        'success': True, 
        'message': f'Status updated to {new_status}',
        'new_status': new_status
    })


def save_signature(signature_data, filename):
    """Save base64 signature data to file."""
    try:
        # Create signatures directory if it doesn't exist
        signature_dir = os.path.join('fairgreen', 'static', 'signatures')
        os.makedirs(signature_dir, exist_ok=True)
        
        # Remove data:image/png;base64, prefix if present
        if signature_data.startswith('data:image'):
            signature_data = signature_data.split(',')[1]
        
        # Decode base64 data
        signature_binary = base64.b64decode(signature_data)
        
        # Save to file
        file_path = os.path.join(signature_dir, filename)
        with open(file_path, 'wb') as f:
            f.write(signature_binary)
        
        # Return relative path for database storage
        return f'signatures/{filename}'
    except Exception as e:
        print(f"Error saving signature: {e}")
        return None

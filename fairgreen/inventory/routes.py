"""Inventory routes for equipment tracking."""

from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from sqlalchemy import or_, desc, asc
from ..extensions import db
from ..models import Inventory, ServiceRequest, User, InventoryStatus
from ..auth.utils import staff_required, admin_required
from .forms import InventorySearchForm, InventoryStatusForm, InventoryEditForm
from . import bp


@bp.route('/')
@staff_required
def index():
    """Inventory list with search, filtering, and pagination."""
    # Get query parameters
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    status_filter = request.args.get('status_filter', 'all')
    sort_by = request.args.get('sort_by', 'created_at_desc')
    
    # Create search form and populate with current values
    search_form = InventorySearchForm()
    search_form.search_query.data = search
    search_form.status_filter.data = status_filter
    search_form.sort_by.data = sort_by
    
    # Build base query
    query = Inventory.query.join(ServiceRequest).join(User)
    
    # Apply search filter
    if search:
        query = query.filter(
            or_(
                Inventory.equipment_name.contains(search),
                Inventory.serial_number.contains(search),
                User.name.contains(search),
                User.phone.contains(search)
            )
        )
    
    # Apply status filter
    if status_filter == 'under_repair':
        query = query.filter(Inventory.status == InventoryStatus.UNDER_REPAIR)
    elif status_filter == 'returned':
        query = query.filter(Inventory.status == InventoryStatus.RETURNED)
    
    # Apply sorting
    if sort_by == 'created_at_desc':
        query = query.order_by(desc(Inventory.created_at))
    elif sort_by == 'created_at_asc':
        query = query.order_by(asc(Inventory.created_at))
    elif sort_by == 'equipment_name':
        query = query.order_by(asc(Inventory.equipment_name))
    elif sort_by == 'serial_number':
        query = query.order_by(asc(Inventory.serial_number))
    elif sort_by == 'status':
        query = query.order_by(asc(Inventory.status))
    
    # Paginate results
    inventory_items = query.paginate(
        page=page, per_page=20, error_out=False
    )
    
    # Get summary statistics
    total_items = Inventory.query.count()
    under_repair = Inventory.query.filter(Inventory.status == InventoryStatus.UNDER_REPAIR).count()
    returned = Inventory.query.filter(Inventory.status == InventoryStatus.RETURNED).count()
    
    stats = {
        'total_items': total_items,
        'under_repair': under_repair,
        'returned': returned
    }
    
    return render_template('inventory/index.html', 
                         title='Inventory Management',
                         inventory_items=inventory_items,
                         search_form=search_form,
                         stats=stats,
                         search=search,
                         status_filter=status_filter,
                         sort_by=sort_by)


@bp.route('/item/<int:item_id>')
@staff_required
def view_item(item_id):
    """View detailed inventory item information."""
    from datetime import datetime
    item = Inventory.query.get_or_404(item_id)
    return render_template('inventory/view_item.html',
                         title=f'Inventory Item - {item.serial_number}',
                         item=item,
                         current_time=datetime.now(),
                         moment=lambda: datetime.now())


@bp.route('/item/<int:item_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_item(item_id):
    """Edit inventory item (Admin only)."""
    item = Inventory.query.get_or_404(item_id)
    form = InventoryEditForm()
    
    if form.validate_on_submit():
        # Check if serial number is unique (excluding current item)
        existing_item = Inventory.query.filter(
            Inventory.serial_number == form.serial_number.data,
            Inventory.id != item_id
        ).first()
        
        if existing_item:
            flash('An inventory item with this serial number already exists.', 'error')
        else:
            # Update item
            item.equipment_name = form.equipment_name.data
            item.serial_number = form.serial_number.data
            
            # Convert status string to enum
            if form.status.data == InventoryStatus.UNDER_REPAIR.value:
                item.status = InventoryStatus.UNDER_REPAIR
            elif form.status.data == InventoryStatus.RETURNED.value:
                item.status = InventoryStatus.RETURNED
            
            # Update service request if needed
            if item.service_request:
                item.service_request.equipment_name = form.equipment_name.data
                item.service_request.serial_number = form.serial_number.data
            
            db.session.commit()
            flash(f'Inventory item {item.serial_number} updated successfully.', 'success')
            return redirect(url_for('inventory.view_item', item_id=item.id))
    
    elif request.method == 'GET':
        # Populate form with current data
        form.equipment_name.data = item.equipment_name
        form.serial_number.data = item.serial_number
        form.status.data = item.status.value
        form.notes.data = ''
    
    from datetime import datetime
    return render_template('inventory/edit_item.html',
                         title=f'Edit Inventory Item - {item.serial_number}',
                         form=form,
                         item=item,
                         current_time=datetime.now())


@bp.route('/item/<int:item_id>/update-status', methods=['POST'])
@admin_required
def update_item_status(item_id):
    """Update inventory item status via AJAX (Admin only)."""
    item = Inventory.query.get_or_404(item_id)
    
    data = request.get_json()
    new_status = data.get('status')
    notes = data.get('notes', '')
    
    # Validate status
    valid_statuses = [InventoryStatus.UNDER_REPAIR.value, InventoryStatus.RETURNED.value]
    if new_status not in valid_statuses:
        return jsonify({'success': False, 'message': 'Invalid status'}), 400
    
    # Update status
    if new_status == InventoryStatus.UNDER_REPAIR.value:
        item.status = InventoryStatus.UNDER_REPAIR
    elif new_status == InventoryStatus.RETURNED.value:
        item.status = InventoryStatus.RETURNED
    
    # Update related service request status if needed
    if item.service_request:
        if new_status == InventoryStatus.RETURNED.value:
            from ..models import ServiceStatus
            if item.service_request.status != ServiceStatus.COMPLETED:
                item.service_request.status = ServiceStatus.COMPLETED
                if not item.service_request.time_out:
                    from datetime import datetime
                    item.service_request.time_out = datetime.utcnow()
        elif new_status == InventoryStatus.UNDER_REPAIR.value:
            from ..models import ServiceStatus
            if item.service_request.status == ServiceStatus.COMPLETED:
                item.service_request.status = ServiceStatus.IN_PROGRESS
                item.service_request.time_out = None
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': f'Status updated to {new_status}',
        'new_status': new_status
    })


@bp.route('/item/<int:item_id>/update-notes', methods=['POST'])
@admin_required
def update_notes(item_id):
    """Update inventory item notes (Admin only)."""
    item = Inventory.query.get_or_404(item_id)
    
    notes = request.form.get('notes', '').strip()
    
    # Update notes
    item.notes = notes if notes else None
    
    db.session.commit()
    
    flash('Item notes updated successfully.', 'success')
    return redirect(url_for('inventory.view_item', item_id=item.id))


@bp.route('/item/<int:item_id>/delete', methods=['POST'])
@admin_required
def delete_item(item_id):
    """Delete inventory item (Admin only)."""
    item = Inventory.query.get_or_404(item_id)
    
    # Check if item can be deleted (only if service request is completed)
    if item.service_request and item.service_request.status.value != 'Completed':
        flash('Cannot delete inventory item with active service request.', 'error')
        return redirect(url_for('inventory.view_item', item_id=item.id))
    
    # Store serial number for flash message
    serial_number = item.serial_number
    
    # Delete the item
    db.session.delete(item)
    db.session.commit()
    
    flash(f'Inventory item {serial_number} has been deleted.', 'success')
    return redirect(url_for('inventory.index'))


@bp.route('/stats')
@staff_required
def stats():
    """Inventory statistics and analytics."""
    # Get basic statistics
    total_items = Inventory.query.count()
    under_repair = Inventory.query.filter(Inventory.status == InventoryStatus.UNDER_REPAIR).count()
    returned = Inventory.query.filter(Inventory.status == InventoryStatus.RETURNED).count()
    
    # Get equipment type statistics
    from sqlalchemy import func, case
    equipment_stats = db.session.query(
        Inventory.equipment_name,
        func.count(Inventory.id).label('count'),
        func.sum(case((Inventory.status == InventoryStatus.UNDER_REPAIR, 1), else_=0)).label('under_repair'),
        func.sum(case((Inventory.status == InventoryStatus.RETURNED, 1), else_=0)).label('returned')
    ).group_by(Inventory.equipment_name).order_by(desc('count')).limit(10).all()
    
    # Get monthly trends (last 12 months)
    from datetime import datetime, timedelta
    from dateutil.relativedelta import relativedelta
    
    end_date = datetime.now()
    start_date = end_date - relativedelta(months=11)
    
    monthly_stats = []
    current_date = start_date.replace(day=1)
    
    while current_date <= end_date:
        next_month = current_date + relativedelta(months=1)
        
        month_intake = Inventory.query.filter(
            Inventory.created_at >= current_date,
            Inventory.created_at < next_month
        ).count()
        
        month_returned = Inventory.query.filter(
            Inventory.status == InventoryStatus.RETURNED,
            Inventory.updated_at >= current_date,
            Inventory.updated_at < next_month
        ).count()
        
        monthly_stats.append({
            'month': current_date.strftime('%Y-%m'),
            'month_name': current_date.strftime('%b %Y'),
            'intake': month_intake,
            'returned': month_returned
        })
        
        current_date = next_month
    
    stats = {
        'total_items': total_items,
        'under_repair': under_repair,
        'returned': returned,
        'equipment_stats': equipment_stats,
        'monthly_stats': monthly_stats
    }
    
    return render_template('inventory/stats.html',
                         title='Inventory Statistics',
                         stats=stats)

"""Admin routes."""

from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required
from ..extensions import db
from ..models import User, ServiceRequest, Inventory, ServiceCategory
from ..auth.utils import admin_required
from . import bp


@bp.route('/dashboard')
@admin_required
def dashboard():
    """Admin dashboard."""
    # Get basic statistics
    total_users = User.query.count()
    total_requests = ServiceRequest.query.count()
    pending_requests = ServiceRequest.query.filter_by(status='Pending').count()
    completed_requests = ServiceRequest.query.filter_by(status='Completed').count()
    
    # Recent service requests
    recent_requests = ServiceRequest.query.order_by(
        ServiceRequest.created_at.desc()
    ).limit(10).all()
    
    stats = {
        'total_users': total_users,
        'total_requests': total_requests,
        'pending_requests': pending_requests,
        'completed_requests': completed_requests
    }
    
    return render_template('admin/dashboard.html', 
                         title='Admin Dashboard', 
                         stats=stats, 
                         recent_requests=recent_requests)


@bp.route('/users')
@admin_required
def users():
    """User management."""
    page = request.args.get('page', 1, type=int)
    users = User.query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=25, error_out=False
    )
    
    return render_template('admin/users.html', title='User Management', users=users)

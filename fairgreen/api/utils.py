"""API utility functions for authentication and authorization."""

from functools import wraps
from flask_jwt_extended import get_jwt, get_jwt_identity
from ..models import User, UserRole
from .errors import forbidden, unauthorized


def require_roles(*roles):
    """Decorator to require specific user roles for API endpoints."""
    
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get current user from JWT
            current_user_id = get_jwt_identity()
            if not current_user_id:
                return unauthorized('Authentication required')
            
            user = User.query.get(current_user_id)
            if not user:
                return unauthorized('User not found')
            
            # Check if user has required role
            if user.role not in roles:
                return forbidden('Insufficient permissions')
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def get_current_user():
    """Get the current authenticated user from JWT token."""
    
    current_user_id = get_jwt_identity()
    if not current_user_id:
        return None
    
    return User.query.get(current_user_id)


def admin_required(f):
    """Decorator to require admin role."""
    return require_roles(UserRole.ADMIN)(f)


def officer_or_admin_required(f):
    """Decorator to require officer or admin role."""
    return require_roles(UserRole.OFFICER, UserRole.ADMIN)(f)


def parse_pagination_params(request):
    """Parse pagination parameters from request."""
    
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 25, type=int), 100)  # Max 100 items per page
    
    return page, per_page


def format_pagination_meta(pagination):
    """Format pagination metadata for API response."""
    
    return {
        'page': pagination.page,
        'per_page': pagination.per_page,
        'total': pagination.total,
        'pages': pagination.pages,
        'has_prev': pagination.has_prev,
        'has_next': pagination.has_next,
        'prev_num': pagination.prev_num,
        'next_num': pagination.next_num
    }

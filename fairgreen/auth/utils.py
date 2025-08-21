"""Authentication utilities and decorators."""

from functools import wraps
from flask import redirect, url_for, flash, abort
from flask_login import current_user
from ..models import UserRole


def roles_required(*roles):
    """Decorator to require specific roles for a view."""
    def decorator(func):
        @wraps(func)
        def decorated_view(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'info')
                return redirect(url_for('auth.login'))
            
            # Convert string roles to UserRole enum
            required_roles = []
            for role in roles:
                if isinstance(role, str):
                    required_roles.append(getattr(UserRole, role.upper(), None))
                else:
                    required_roles.append(role)
            
            if not any(current_user.role == role for role in required_roles):
                abort(403)
            
            return func(*args, **kwargs)
        return decorated_view
    return decorator


def roles_accepted(*roles):
    """Decorator to accept any of the specified roles."""
    def decorator(func):
        @wraps(func)
        def decorated_view(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'info')
                return redirect(url_for('auth.login'))
            
            # Convert string roles to UserRole enum
            accepted_roles = []
            for role in roles:
                if isinstance(role, str):
                    if role.upper() == 'ADMIN':
                        accepted_roles.append(UserRole.ADMIN)
                    elif role.upper() == 'OFFICER':
                        accepted_roles.append(UserRole.OFFICER)
                    elif role.upper() == 'CLIENT':
                        accepted_roles.append(UserRole.CLIENT)
                else:
                    accepted_roles.append(role)
            
            if not any(current_user.role == role for role in accepted_roles):
                abort(403)
            
            return func(*args, **kwargs)
        return decorated_view
    return decorator


def admin_required(func):
    """Decorator to require admin role."""
    return roles_required('ADMIN')(func)


def staff_required(func):
    """Decorator to require admin or officer role."""
    return roles_accepted('ADMIN', 'OFFICER')(func)

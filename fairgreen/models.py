"""Database models for Fairgreen Service Management System."""

from datetime import datetime, timedelta
from enum import Enum
import secrets
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db


class UserRole(Enum):
    """User role enumeration."""
    ADMIN = 'Admin'
    OFFICER = 'Service Delivery Officer'
    CLIENT = 'Client'


class ServiceStatus(Enum):
    """Service request status enumeration."""
    PENDING = 'Pending'
    IN_PROGRESS = 'In Progress'
    COMPLETED = 'Completed'


class InventoryStatus(Enum):
    """Inventory item status enumeration."""
    UNDER_REPAIR = 'Under Repair'
    RETURNED = 'Returned'


class User(UserMixin, db.Model):
    """User model for authentication and role management."""
    
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(UserRole), nullable=False, default=UserRole.CLIENT)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    service_requests = db.relationship('ServiceRequest', backref='client', lazy='dynamic',
                                     foreign_keys='ServiceRequest.client_id')
    password_reset_tokens = db.relationship('PasswordResetToken', backref='user', lazy='dynamic',
                                           cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set user password."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash."""
        return check_password_hash(self.password_hash, password)
    
    def has_role(self, role):
        """Check if user has specific role."""
        if isinstance(role, str):
            return self.role.value == role
        return self.role == role
    
    def has_any_role(self, *roles):
        """Check if user has any of the specified roles."""
        return any(self.has_role(role) for role in roles)
    
    def generate_reset_token(self):
        """Generate a password reset token."""
        # Invalidate any existing tokens
        PasswordResetToken.query.filter_by(user_id=self.id).delete()
        
        # Create new token
        token = PasswordResetToken(
            user_id=self.id,
            token=secrets.token_urlsafe(32),
            expires_at=datetime.utcnow() + timedelta(hours=1)
        )
        db.session.add(token)
        db.session.commit()
        return token.token
    
    @staticmethod
    def verify_reset_token(token):
        """Verify a password reset token and return the user."""
        reset_token = PasswordResetToken.query.filter_by(token=token).first()
        if reset_token and reset_token.is_valid():
            return reset_token.user
        return None
    
    def __repr__(self):
        return f'<User {self.email}>'


class PasswordResetToken(db.Model):
    """Password reset tokens for secure password recovery."""
    
    __tablename__ = 'password_reset_tokens'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    token = db.Column(db.String(255), unique=True, nullable=False, index=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    used_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def is_valid(self):
        """Check if token is valid (not expired and not used)."""
        return (
            datetime.utcnow() < self.expires_at and
            self.used_at is None
        )
    
    def mark_as_used(self):
        """Mark token as used."""
        self.used_at = datetime.utcnow()
        db.session.commit()
    
    def __repr__(self):
        return f'<PasswordResetToken {self.token[:8]}...>'


class ServiceCategory(db.Model):
    """Service categories for organizing service types."""
    
    __tablename__ = 'service_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    service_requests = db.relationship('ServiceRequest', backref='category', lazy='dynamic')
    
    def __repr__(self):
        return f'<ServiceCategory {self.name}>'


class ServiceRequest(db.Model):
    """Service request model for tracking repair requests."""
    
    __tablename__ = 'service_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('service_categories.id'), nullable=True)
    
    # Equipment details
    equipment_name = db.Column(db.String(200), nullable=False)
    serial_number = db.Column(db.String(100), nullable=False, index=True)
    fault_description = db.Column(db.Text, nullable=False)
    
    # Timing
    time_in = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    time_out = db.Column(db.DateTime, nullable=True)
    
    # Status
    status = db.Column(db.Enum(ServiceStatus), nullable=False, default=ServiceStatus.PENDING)
    
    # Digital signatures (stored as base64 or file paths)
    digital_signature_in = db.Column(db.Text, nullable=True)
    digital_signature_out = db.Column(db.Text, nullable=True)
    
    # Service agreement
    service_agreement = db.Column(db.Boolean, nullable=False, default=False)
    
    # Additional notes
    notes = db.Column(db.Text)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    inventory_items = db.relationship('Inventory', backref='service_request', lazy='dynamic')
    
    @property
    def is_completed(self):
        """Check if service request is completed."""
        return self.status == ServiceStatus.COMPLETED
    
    @property
    def duration_days(self):
        """Calculate service duration in days."""
        if self.time_out:
            return (self.time_out - self.time_in).days
        return (datetime.utcnow() - self.time_in).days
    
    def __repr__(self):
        return f'<ServiceRequest {self.id}: {self.equipment_name}>'


class Inventory(db.Model):
    """Inventory model for tracking equipment status."""
    
    __tablename__ = 'inventory'
    
    id = db.Column(db.Integer, primary_key=True)
    service_request_id = db.Column(db.Integer, db.ForeignKey('service_requests.id'), nullable=False)
    
    # Equipment details
    equipment_name = db.Column(db.String(200), nullable=False)
    serial_number = db.Column(db.String(100), nullable=False, index=True)
    
    # Status
    status = db.Column(db.Enum(InventoryStatus), nullable=False, default=InventoryStatus.UNDER_REPAIR)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @property
    def is_returned(self):
        """Check if inventory item is returned."""
        return self.status == InventoryStatus.RETURNED
    
    def __repr__(self):
        return f'<Inventory {self.serial_number}: {self.status.value}>'


# Create default service categories
def create_default_categories():
    """Create default service categories if they don't exist."""
    default_categories = [
        {'name': 'Networking', 'description': 'Network equipment and connectivity services'},
        {'name': 'Server Solutions', 'description': 'Server hardware and software services'},
        {'name': 'Storage', 'description': 'Data storage and backup solutions'},
        {'name': 'Desktop Support', 'description': 'Desktop and laptop computer support'},
        {'name': 'Security', 'description': 'Security systems and access control'},
    ]
    
    for cat_data in default_categories:
        category = ServiceCategory.query.filter_by(name=cat_data['name']).first()
        if not category:
            category = ServiceCategory(**cat_data)
            db.session.add(category)
    
    db.session.commit()


# Flask-Login user loader
from .extensions import login_manager

@login_manager.user_loader
def load_user(user_id):
    """Load user for Flask-Login."""
    return User.query.get(int(user_id))

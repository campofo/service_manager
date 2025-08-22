"""Admin forms for dashboard and management operations."""

from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, PasswordField, BooleanField, SubmitField, DateField
from wtforms.validators import DataRequired, Email, Length, ValidationError, Optional, EqualTo
from datetime import datetime, date
from ..models import User, UserRole


class UserCreateForm(FlaskForm):
    """Form for creating new users."""
    
    name = StringField('Full Name', validators=[
        DataRequired(message='Full name is required.'),
        Length(min=2, max=100, message='Name must be between 2 and 100 characters.')
    ])
    
    email = StringField('Email Address', validators=[
        DataRequired(message='Email address is required.'),
        Email(message='Please enter a valid email address.'),
        Length(max=120, message='Email must be less than 120 characters.')
    ])
    
    phone = StringField('Phone Number', validators=[
        DataRequired(message='Phone number is required.'),
        Length(min=10, max=20, message='Phone number must be between 10 and 20 characters.')
    ])
    
    role = SelectField('User Role', validators=[
        DataRequired(message='Please select a user role.')
    ], choices=[
        (UserRole.ADMIN.value, 'Administrator'),
        (UserRole.OFFICER.value, 'Service Delivery Officer'),
        (UserRole.CLIENT.value, 'Client')
    ])
    
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required.'),
        Length(min=6, max=100, message='Password must be between 6 and 100 characters.')
    ])
    
    password_confirm = PasswordField('Confirm Password', validators=[
        DataRequired(message='Please confirm the password.'),
        EqualTo('password', message='Passwords must match.')
    ])
    
    submit = SubmitField('Create User')
    
    def validate_email(self, email):
        """Check if email is already registered."""
        user = User.query.filter_by(email=email.data.lower()).first()
        if user:
            raise ValidationError('Email address is already registered.')


class UserEditForm(FlaskForm):
    """Form for editing existing users."""
    
    name = StringField('Full Name', validators=[
        DataRequired(message='Full name is required.'),
        Length(min=2, max=100, message='Name must be between 2 and 100 characters.')
    ])
    
    email = StringField('Email Address', validators=[
        DataRequired(message='Email address is required.'),
        Email(message='Please enter a valid email address.'),
        Length(max=120, message='Email must be less than 120 characters.')
    ])
    
    phone = StringField('Phone Number', validators=[
        DataRequired(message='Phone number is required.'),
        Length(min=10, max=20, message='Phone number must be between 10 and 20 characters.')
    ])
    
    role = SelectField('User Role', validators=[
        DataRequired(message='Please select a user role.')
    ], choices=[
        (UserRole.ADMIN.value, 'Administrator'),
        (UserRole.OFFICER.value, 'Service Delivery Officer'),
        (UserRole.CLIENT.value, 'Client')
    ])
    
    submit = SubmitField('Update User')
    
    def __init__(self, user=None, *args, **kwargs):
        super(UserEditForm, self).__init__(*args, **kwargs)
        self.user = user
    
    def validate_email(self, email):
        """Check if email is already registered by another user."""
        if self.user and email.data.lower() != self.user.email.lower():
            user = User.query.filter_by(email=email.data.lower()).first()
            if user:
                raise ValidationError('Email address is already registered.')


class UserPasswordResetForm(FlaskForm):
    """Form for resetting user passwords."""
    
    password = PasswordField('New Password', validators=[
        DataRequired(message='Password is required.'),
        Length(min=6, max=100, message='Password must be between 6 and 100 characters.')
    ])
    
    password_confirm = PasswordField('Confirm Password', validators=[
        DataRequired(message='Please confirm the password.'),
        EqualTo('password', message='Passwords must match.')
    ])
    
    submit = SubmitField('Reset Password')


class ExportForm(FlaskForm):
    """Form for data export options."""
    
    data_type = SelectField('Data Type', validators=[
        DataRequired(message='Please select data type to export.')
    ], choices=[
        ('service_requests', 'Service Requests'),
        ('inventory', 'Inventory Items'),
        ('users', 'Users'),
        ('analytics', 'Analytics Report')
    ])
    
    date_from = DateField('From Date', validators=[Optional()], default=date.today().replace(day=1))
    date_to = DateField('To Date', validators=[Optional()], default=date.today())
    
    include_completed = BooleanField('Include Completed Requests', default=True)
    include_pending = BooleanField('Include Pending Requests', default=True)
    include_in_progress = BooleanField('Include In Progress Requests', default=True)
    
    submit = SubmitField('Export to Excel')
    
    def validate_date_range(self):
        """Validate date range."""
        if self.date_from.data and self.date_to.data:
            if self.date_from.data > self.date_to.data:
                raise ValidationError('From date must be before to date.')


class BulkStatusUpdateForm(FlaskForm):
    """Form for bulk status updates."""
    
    request_ids = StringField('Request IDs', validators=[
        DataRequired(message='Please provide request IDs.')
    ], render_kw={
        'placeholder': 'Enter comma-separated request IDs (e.g., 1,2,3)',
        'class': 'form-control'
    })
    
    new_status = SelectField('New Status', validators=[
        DataRequired(message='Please select new status.')
    ], choices=[
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed')
    ])
    
    notes = TextAreaField('Bulk Update Notes', validators=[
        Optional(),
        Length(max=500, message='Notes cannot exceed 500 characters.')
    ])
    
    submit = SubmitField('Update Selected Requests')
    
    def validate_request_ids(self, request_ids):
        """Validate request IDs format."""
        try:
            ids = [int(id.strip()) for id in request_ids.data.split(',')]
            if not ids:
                raise ValidationError('Please provide at least one request ID.')
        except ValueError:
            raise ValidationError('Request IDs must be comma-separated numbers.')


class AdminSearchForm(FlaskForm):
    """Advanced search form for admin dashboard."""
    
    search_term = StringField('Search Term', validators=[
        Optional(),
        Length(max=100, message='Search term cannot exceed 100 characters.')
    ], render_kw={
        'placeholder': 'Search requests, clients, equipment...',
        'class': 'form-control'
    })
    
    search_type = SelectField('Search In', choices=[
        ('all', 'All Fields'),
        ('client', 'Client Information'),
        ('equipment', 'Equipment Details'),
        ('requests', 'Service Requests Only'),
        ('inventory', 'Inventory Only')
    ], default='all')
    
    status_filter = SelectField('Status Filter', choices=[
        ('all', 'All Statuses'),
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed')
    ], default='all')
    
    date_from = DateField('From Date', validators=[Optional()])
    date_to = DateField('To Date', validators=[Optional()])
    
    submit = SubmitField('Search')


class SystemSettingsForm(FlaskForm):
    """Form for system settings management."""
    
    company_name = StringField('Company Name', validators=[
        DataRequired(message='Company name is required.'),
        Length(min=2, max=200, message='Company name must be between 2 and 200 characters.')
    ])
    
    company_phone = StringField('Company Phone', validators=[
        DataRequired(message='Company phone is required.'),
        Length(min=10, max=20, message='Phone number must be between 10 and 20 characters.')
    ])
    
    company_email = StringField('Company Email', validators=[
        DataRequired(message='Company email is required.'),
        Email(message='Please enter a valid email address.')
    ])
    
    records_per_page = SelectField('Records Per Page', validators=[
        DataRequired()
    ], choices=[
        ('10', '10'),
        ('25', '25'),
        ('50', '50'),
        ('100', '100')
    ], default='25')
    
    enable_email_notifications = BooleanField('Enable Email Notifications', default=True)
    enable_sms_notifications = BooleanField('Enable SMS Notifications', default=False)
    
    backup_retention_days = SelectField('Backup Retention (Days)', choices=[
        ('7', '7 Days'),
        ('30', '30 Days'),
        ('90', '90 Days'),
        ('365', '1 Year')
    ], default='30')
    
    submit = SubmitField('Save Settings')


class BulkInventoryUpdateForm(FlaskForm):
    """Form for bulk inventory status updates."""
    
    inventory_ids = StringField('Inventory IDs', validators=[
        DataRequired(message='Please provide inventory IDs.')
    ], render_kw={
        'placeholder': 'Enter comma-separated inventory IDs (e.g., 1,2,3)',
        'class': 'form-control'
    })
    
    new_status = SelectField('New Status', validators=[
        DataRequired(message='Please select new status.')
    ], choices=[
        ('Under Repair', 'Under Repair'),
        ('Returned', 'Returned')
    ])
    
    notes = TextAreaField('Bulk Update Notes', validators=[
        Optional(),
        Length(max=500, message='Notes cannot exceed 500 characters.')
    ])
    
    submit = SubmitField('Update Selected Items')
    
    def validate_inventory_ids(self, inventory_ids):
        """Validate inventory IDs format."""
        try:
            ids = [int(id.strip()) for id in inventory_ids.data.split(',')]
            if not ids:
                raise ValidationError('Please provide at least one inventory ID.')
        except ValueError:
            raise ValidationError('Inventory IDs must be comma-separated numbers.')

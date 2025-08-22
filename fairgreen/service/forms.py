"""Service request forms using Flask-WTF."""

from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, BooleanField, SubmitField, HiddenField, DateTimeField
from wtforms.validators import DataRequired, Email, Length, ValidationError, Optional
from datetime import datetime
from ..models import ServiceCategory, User, ServiceRequest


class DeviceIntakeForm(FlaskForm):
    """Device intake form for logging new service requests."""
    
    # Client Information
    client_name = StringField('Client Name', validators=[
        DataRequired(message='Client name is required.'),
        Length(min=2, max=100, message='Client name must be between 2 and 100 characters.')
    ])
    
    client_email = StringField('Client Email', validators=[
        DataRequired(message='Client email is required.'),
        Email(message='Please enter a valid email address.'),
        Length(max=120, message='Email must be less than 120 characters.')
    ])
    
    client_phone = StringField('Client Phone', validators=[
        DataRequired(message='Client phone number is required.'),
        Length(min=10, max=20, message='Phone number must be between 10 and 20 characters.')
    ])
    
    # Equipment Information
    equipment_name = StringField('Equipment Name', validators=[
        DataRequired(message='Equipment name is required.'),
        Length(min=2, max=200, message='Equipment name must be between 2 and 200 characters.')
    ])
    
    serial_number = StringField('Serial Number', validators=[
        DataRequired(message='Serial number is required.'),
        Length(min=3, max=100, message='Serial number must be between 3 and 100 characters.')
    ])
    
    service_category = SelectField('Service Category', validators=[
        DataRequired(message='Please select a service category.')
    ], choices=[])  # Will be populated in the view
    
    fault_description = TextAreaField('Fault Description', validators=[
        DataRequired(message='Fault description is required.'),
        Length(min=10, max=1000, message='Fault description must be between 10 and 1000 characters.')
    ])
    
    # Time In
    time_in = DateTimeField('Time In', validators=[
        DataRequired(message='Time in is required.')
    ], default=datetime.now)
    
    # Service Agreement
    service_agreement = BooleanField('Service Agreement', validators=[
        DataRequired(message='You must accept the service agreement.')
    ])
    
    # Digital Signature (stored as base64 encoded string)
    digital_signature_in = HiddenField('Digital Signature In')
    
    # Notes (optional)
    notes = TextAreaField('Additional Notes', validators=[
        Optional(),
        Length(max=500, message='Notes cannot exceed 500 characters.')
    ])
    
    submit = SubmitField('Submit Device for Service')
    
    def __init__(self, *args, **kwargs):
        super(DeviceIntakeForm, self).__init__(*args, **kwargs)
        # Populate service categories
        self.service_category.choices = [
            (cat.id, cat.name) for cat in ServiceCategory.query.order_by(ServiceCategory.name).all()
        ]
        if not self.service_category.choices:
            self.service_category.choices = [('', 'No categories available')]
    
    def validate_serial_number(self, serial_number):
        """Check if serial number is not already in service (pending or in progress)."""
        existing_request = ServiceRequest.query.filter(
            ServiceRequest.serial_number == serial_number.data,
            ServiceRequest.status.in_(['Pending', 'In Progress'])
        ).first()
        if existing_request:
            raise ValidationError(f'Equipment with serial number {serial_number.data} is already in service.')
    
    def validate_client_email(self, client_email):
        """Validate client email format and create client if doesn't exist."""
        # Basic email validation is handled by Email() validator
        pass
    
    def validate_digital_signature_in(self, digital_signature_in):
        """Validate that digital signature is provided."""
        if not digital_signature_in.data:
            raise ValidationError('Digital signature is required.')


class DeviceSearchForm(FlaskForm):
    """Search form for finding devices during collection."""
    
    search_query = StringField('Search', validators=[
        DataRequired(message='Please enter a search term.'),
        Length(min=3, max=100, message='Search term must be between 3 and 100 characters.')
    ], render_kw={
        'placeholder': 'Enter client phone, email, or serial number...',
        'class': 'form-control'
    })
    
    search_type = SelectField('Search By', choices=[
        ('phone', 'Client Phone'),
        ('email', 'Client Email'),
        ('serial', 'Serial Number'),
        ('all', 'All Fields')
    ], default='all')
    
    submit = SubmitField('Search')


class DeviceCollectionForm(FlaskForm):
    """Device collection form for completing service requests."""
    
    # Service request ID (hidden)
    service_request_id = HiddenField('Service Request ID', validators=[
        DataRequired()
    ])
    
    # Time Out
    time_out = DateTimeField('Time Out', validators=[
        DataRequired(message='Time out is required.')
    ], default=datetime.now)
    
    # Client confirmation
    device_received = BooleanField('Device Fixed and Received', validators=[
        DataRequired(message='Client must confirm device has been fixed and received.')
    ])
    
    # Digital signature out
    digital_signature_out = HiddenField('Digital Signature Out')
    
    # Collection notes (optional)
    collection_notes = TextAreaField('Collection Notes', validators=[
        Optional(),
        Length(max=500, message='Collection notes cannot exceed 500 characters.')
    ])
    
    submit = SubmitField('Complete Service Request')
    
    def validate_digital_signature_out(self, digital_signature_out):
        """Validate that digital signature is provided."""
        if not digital_signature_out.data:
            raise ValidationError('Client digital signature is required for device collection.')
    
    def validate_service_request_id(self, service_request_id):
        """Validate that service request exists and is not already completed."""
        request = ServiceRequest.query.get(service_request_id.data)
        if not request:
            raise ValidationError('Invalid service request.')
        if request.status == 'Completed':
            raise ValidationError('This service request has already been completed.')


class ServiceRequestStatusForm(FlaskForm):
    """Form for updating service request status (Admin/Officer only)."""
    
    status = SelectField('Status', validators=[
        DataRequired(message='Please select a status.')
    ], choices=[
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed')
    ])
    
    notes = TextAreaField('Status Update Notes', validators=[
        Optional(),
        Length(max=500, message='Notes cannot exceed 500 characters.')
    ])
    
    submit = SubmitField('Update Status')

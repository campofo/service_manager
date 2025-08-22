"""Inventory management forms using Flask-WTF."""

from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional
from ..models import InventoryStatus


class InventorySearchForm(FlaskForm):
    """Search form for filtering inventory items."""
    
    search_query = StringField('Search', validators=[
        Optional(),
        Length(max=100, message='Search query must be less than 100 characters.')
    ], render_kw={
        'placeholder': 'Search by equipment name, serial number, or client...',
        'class': 'form-control'
    })
    
    status_filter = SelectField('Status Filter', choices=[
        ('all', 'All Status'),
        ('under_repair', 'Under Repair'),
        ('returned', 'Returned')
    ], default='all')
    
    sort_by = SelectField('Sort By', choices=[
        ('created_at_desc', 'Newest First'),
        ('created_at_asc', 'Oldest First'),
        ('equipment_name', 'Equipment Name'),
        ('serial_number', 'Serial Number'),
        ('status', 'Status')
    ], default='created_at_desc')
    
    submit = SubmitField('Apply Filters')


class InventoryStatusForm(FlaskForm):
    """Form for updating inventory item status (Admin only)."""
    
    status = SelectField('Status', validators=[
        DataRequired(message='Please select a status.')
    ], choices=[
        (InventoryStatus.UNDER_REPAIR.value, 'Under Repair'),
        (InventoryStatus.RETURNED.value, 'Returned')
    ])
    
    notes = TextAreaField('Update Notes', validators=[
        Optional(),
        Length(max=500, message='Notes cannot exceed 500 characters.')
    ], render_kw={
        'rows': 3,
        'placeholder': 'Optional notes about the status update...'
    })
    
    submit = SubmitField('Update Status')


class InventoryEditForm(FlaskForm):
    """Form for editing inventory item details (Admin only)."""
    
    equipment_name = StringField('Equipment Name', validators=[
        DataRequired(message='Equipment name is required.'),
        Length(min=2, max=200, message='Equipment name must be between 2 and 200 characters.')
    ])
    
    serial_number = StringField('Serial Number', validators=[
        DataRequired(message='Serial number is required.'),
        Length(min=3, max=100, message='Serial number must be between 3 and 100 characters.')
    ])
    
    status = SelectField('Status', validators=[
        DataRequired(message='Please select a status.')
    ], choices=[
        (InventoryStatus.UNDER_REPAIR.value, 'Under Repair'),
        (InventoryStatus.RETURNED.value, 'Returned')
    ])
    
    notes = TextAreaField('Notes', validators=[
        Optional(),
        Length(max=500, message='Notes cannot exceed 500 characters.')
    ], render_kw={
        'rows': 4,
        'placeholder': 'Optional notes about the inventory item...'
    })
    
    submit = SubmitField('Save Changes')

"""Authentication forms using Flask-WTF."""

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from ..models import User, UserRole


class LoginForm(FlaskForm):
    """User login form."""
    
    email = StringField('Email', validators=[
        DataRequired(message='Email is required.'),
        Email(message='Please enter a valid email address.')
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required.')
    ])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')


class RegistrationForm(FlaskForm):
    """User registration form (Admin only)."""
    
    name = StringField('Full Name', validators=[
        DataRequired(message='Full name is required.'),
        Length(min=2, max=100, message='Name must be between 2 and 100 characters.')
    ])
    
    email = StringField('Email', validators=[
        DataRequired(message='Email is required.'),
        Email(message='Please enter a valid email address.'),
        Length(max=120, message='Email must be less than 120 characters.')
    ])
    
    phone = StringField('Phone Number', validators=[
        DataRequired(message='Phone number is required.'),
        Length(min=10, max=20, message='Phone number must be between 10 and 20 characters.')
    ])
    
    role = SelectField('Role', validators=[], choices=[
        ('', 'Select Role (Optional)'),
        (UserRole.CLIENT.value, 'Client'),
        (UserRole.OFFICER.value, 'Service Delivery Officer'),
        (UserRole.ADMIN.value, 'Admin')
    ])
    
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required.'),
        Length(min=8, message='Password must be at least 8 characters long.')
    ])
    
    password2 = PasswordField('Confirm Password', validators=[
        DataRequired(message='Please confirm your password.'),
        EqualTo('password', message='Passwords must match.')
    ])
    
    submit = SubmitField('Register User')
    
    def validate_email(self, email):
        """Check if email is already registered."""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please choose a different one.')


class ChangePasswordForm(FlaskForm):
    """Change password form."""
    
    current_password = PasswordField('Current Password', validators=[
        DataRequired(message='Current password is required.')
    ])
    
    new_password = PasswordField('New Password', validators=[
        DataRequired(message='New password is required.'),
        Length(min=8, message='Password must be at least 8 characters long.')
    ])
    
    new_password2 = PasswordField('Confirm New Password', validators=[
        DataRequired(message='Please confirm your new password.'),
        EqualTo('new_password', message='Passwords must match.')
    ])
    
    submit = SubmitField('Change Password')


class ForgotPasswordForm(FlaskForm):
    """Forgot password form."""
    
    email = StringField('Email', validators=[
        DataRequired(message='Email is required.'),
        Email(message='Please enter a valid email address.')
    ])
    
    submit = SubmitField('Send Password Reset Email')


class ResetPasswordForm(FlaskForm):
    """Reset password form."""
    
    password = PasswordField('New Password', validators=[
        DataRequired(message='Password is required.'),
        Length(min=8, message='Password must be at least 8 characters long.')
    ])
    
    password2 = PasswordField('Confirm New Password', validators=[
        DataRequired(message='Please confirm your password.'),
        EqualTo('password', message='Passwords must match.')
    ])
    
    submit = SubmitField('Reset Password')


class ProfileForm(FlaskForm):
    """User profile form."""
    
    name = StringField('Full Name', validators=[
        DataRequired(message='Full name is required.'),
        Length(min=2, max=100, message='Name must be between 2 and 100 characters.')
    ])
    
    phone = StringField('Phone Number', validators=[
        DataRequired(message='Phone number is required.'),
        Length(min=10, max=20, message='Phone number must be between 10 and 20 characters.')
    ])
    
    submit = SubmitField('Update Profile')

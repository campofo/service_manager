"""Authentication routes."""

from flask import render_template, redirect, url_for, flash, request
from flask_login import current_user, login_user, logout_user, login_required
from ..extensions import db
from ..models import User, UserRole
from . import bp
from .forms import LoginForm, RegistrationForm, ChangePasswordForm, ProfileForm, ForgotPasswordForm, ResetPasswordForm
from .utils import admin_required


@bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login."""
    if current_user.is_authenticated:
        return redirect(url_for('admin.admin_dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            
            # Redirect to next page or dashboard based on role
            next_page = request.args.get('next')
            if not next_page or not next_page.startswith('/'):
                if user.role == UserRole.ADMIN:
                    next_page = url_for('admin.admin_dashboard')
                elif user.role == UserRole.OFFICER:
                    next_page = url_for('service.intake')
                else:
                    next_page = url_for('index')
            
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(next_page)
        
        flash('Invalid email or password.', 'error')
    
    return render_template('auth/login.html', title='Sign In', form=form)


@bp.route('/logout')
@login_required
def logout():
    """User logout."""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


@bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration."""
    # Prevent logged in users from accessing registration
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    form = RegistrationForm()
    
    if form.validate_on_submit():
        # Convert role string to enum, default to CLIENT for public registration
        role_value = form.role.data if form.role.data else UserRole.CLIENT.value
        role_enum = UserRole.CLIENT  # Default role for public registration
        
        # Only admins can assign different roles
        if current_user.is_authenticated and current_user.role == UserRole.ADMIN:
            for role in UserRole:
                if role.value == role_value:
                    role_enum = role
                    break
        
        user = User(
            name=form.name.data,
            email=form.email.data.lower(),
            phone=form.phone.data,
            role=role_enum
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash(f'Account created successfully! Please log in.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html', title='Create Account', form=form)


@bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile management."""
    form = ProfileForm()
    
    if form.validate_on_submit():
        current_user.name = form.name.data
        current_user.phone = form.phone.data
        db.session.commit()
        
        flash('Your profile has been updated successfully.', 'success')
        return redirect(url_for('auth.profile'))
    
    elif request.method == 'GET':
        form.name.data = current_user.name
        form.phone.data = current_user.phone
    
    return render_template('auth/profile.html', title='Profile', form=form)


@bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Change user password."""
    form = ChangePasswordForm()
    
    if form.validate_on_submit():
        if current_user.check_password(form.current_password.data):
            current_user.set_password(form.new_password.data)
            db.session.commit()
            
            flash('Your password has been updated successfully.', 'success')
            return redirect(url_for('auth.profile'))
        else:
            flash('Current password is incorrect.', 'error')
    
    return render_template('auth/change_password.html', title='Change Password', form=form)


@bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Forgot password form."""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = ForgotPasswordForm()
    
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        
        if user:
            # Generate reset token
            token = user.generate_reset_token()
            
            # In a real application, you would send this via email
            # For now, we'll show the reset link in the flash message
            reset_url = url_for('auth.reset_password', token=token, _external=True)
            flash(
                f'Password reset instructions have been sent to your email. '
                f'For testing purposes, your reset link is: {reset_url}',
                'info'
            )
        else:
            # Don't reveal if email exists for security
            flash(
                'If an account with that email exists, you will receive password reset instructions.',
                'info'
            )
        
        return redirect(url_for('auth.login'))
    
    return render_template('auth/forgot_password.html', title='Forgot Password', form=form)


@bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    """Reset password with token."""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    user = User.verify_reset_token(token)
    if not user:
        flash('Invalid or expired reset token.', 'error')
        return redirect(url_for('auth.forgot_password'))
    
    form = ResetPasswordForm()
    
    if form.validate_on_submit():
        user.set_password(form.password.data)
        
        # Mark token as used
        from ..models import PasswordResetToken
        reset_token = PasswordResetToken.query.filter_by(token=token).first()
        if reset_token:
            reset_token.mark_as_used()
        
        db.session.commit()
        
        flash('Your password has been reset successfully. Please log in.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/reset_password.html', title='Reset Password', form=form)


@bp.route('/users')
@admin_required
def users():
    """User management (Admin only)."""
    page = request.args.get('page', 1, type=int)
    users = User.query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=25, error_out=False
    )
    
    return render_template('auth/users.html', title='User Management', users=users)


@bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@admin_required
def toggle_user_status(user_id):
    """Toggle user active status (Admin only)."""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash('You cannot deactivate your own account.', 'error')
        return redirect(url_for('auth.users'))
    
    # This would require adding an 'active' field to the User model
    # For now, we'll just show a message
    flash('User status toggle feature will be implemented.', 'info')
    return redirect(url_for('auth.users'))


@bp.route('/users/<int:user_id>/delete', methods=['POST'])
@admin_required
def delete_user(user_id):
    """Delete user (Admin only)."""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash('You cannot delete your own account.', 'error')
        return redirect(url_for('auth.users'))
    
    # Check if user has service requests
    if user.service_requests.count() > 0:
        flash('Cannot delete user with existing service requests.', 'error')
        return redirect(url_for('auth.users'))
    
    db.session.delete(user)
    db.session.commit()
    
    flash(f'User {user.name} has been deleted.', 'success')
    return redirect(url_for('auth.users'))

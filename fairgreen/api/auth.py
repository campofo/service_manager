"""API authentication endpoints."""

from flask import request, jsonify, current_app
from flask_jwt_extended import (
    create_access_token, 
    create_refresh_token, 
    jwt_required, 
    get_jwt_identity,
    get_jwt
)
from datetime import timedelta

from . import bp
from .errors import bad_request, unauthorized
from .schemas import LoginSchema, TokenSchema, UserSchema
from ..models import User
from ..extensions import limiter


@bp.route('/login', methods=['POST'])
@limiter.limit("5 per minute")
def login():
    """Authenticate user and return JWT tokens."""
    
    # Parse and validate request data
    schema = LoginSchema()
    try:
        data = schema.load(request.get_json() or {})
    except Exception as e:
        return bad_request(f"Invalid request data: {str(e)}")
    
    # Find user by email
    user = User.query.filter_by(email=data['email']).first()
    
    # Verify user exists and password is correct
    if not user or not user.check_password(data['password']):
        return unauthorized('Invalid email or password')
    
    # Create tokens
    additional_claims = {
        'user_id': user.id,
        'role': user.role.value,
        'name': user.name
    }
    
    access_token = create_access_token(
        identity=user.id,
        additional_claims=additional_claims,
        expires_delta=timedelta(seconds=current_app.config['JWT_ACCESS_TOKEN_EXPIRES'])
    )
    
    refresh_token = create_refresh_token(
        identity=user.id,
        expires_delta=timedelta(seconds=current_app.config['JWT_REFRESH_TOKEN_EXPIRES'])
    )
    
    # Prepare response
    token_data = {
        'access_token': access_token,
        'refresh_token': refresh_token,
        'expires_in': current_app.config['JWT_ACCESS_TOKEN_EXPIRES'],
        'token_type': 'Bearer'
    }
    
    token_schema = TokenSchema()
    return jsonify(token_schema.dump(token_data)), 200


@bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
@limiter.limit("10 per minute")
def refresh():
    """Refresh access token using refresh token."""
    
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return unauthorized('User not found')
    
    # Create new access token
    additional_claims = {
        'user_id': user.id,
        'role': user.role.value,
        'name': user.name
    }
    
    new_access_token = create_access_token(
        identity=user.id,
        additional_claims=additional_claims,
        expires_delta=timedelta(seconds=current_app.config['JWT_ACCESS_TOKEN_EXPIRES'])
    )
    
    token_data = {
        'access_token': new_access_token,
        'expires_in': current_app.config['JWT_ACCESS_TOKEN_EXPIRES'],
        'token_type': 'Bearer'
    }
    
    # Return only the new access token (not refresh token)
    return jsonify({
        'access_token': token_data['access_token'],
        'expires_in': token_data['expires_in'],
        'token_type': token_data['token_type']
    }), 200


@bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current authenticated user information."""
    
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return unauthorized('User not found')
    
    user_schema = UserSchema()
    return jsonify(user_schema.dump(user)), 200


@bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """Logout user (token blacklisting would be implemented here in production)."""
    
    # In a production system, you would implement token blacklisting here
    # For now, we'll just return a success message
    # The client should discard the token
    
    return jsonify({'message': 'Successfully logged out'}), 200

"""API error handlers."""

from flask import jsonify
from werkzeug.http import HTTP_STATUS_CODES
from marshmallow import ValidationError
from flask_jwt_extended.exceptions import JWTExtendedException

from . import bp
from .schemas import ErrorSchema


def error_response(status_code, message=None):
    """Generate a JSON error response."""
    payload = {
        'error': HTTP_STATUS_CODES.get(status_code, 'Unknown error'),
        'message': message or HTTP_STATUS_CODES.get(status_code, 'Unknown error'),
        'status_code': status_code
    }
    
    schema = ErrorSchema()
    response = jsonify(schema.dump(payload))
    response.status_code = status_code
    return response


def bad_request(message='Bad request'):
    """Return a 400 bad request error."""
    return error_response(400, message)


def unauthorized(message='Unauthorized'):
    """Return a 401 unauthorized error."""
    return error_response(401, message)


def forbidden(message='Forbidden'):
    """Return a 403 forbidden error."""
    return error_response(403, message)


def not_found(message='Resource not found'):
    """Return a 404 not found error."""
    return error_response(404, message)


def method_not_allowed(message='Method not allowed'):
    """Return a 405 method not allowed error."""
    return error_response(405, message)


def validation_error(message='Validation error'):
    """Return a 422 validation error."""
    return error_response(422, message)


def internal_server_error(message='Internal server error'):
    """Return a 500 internal server error."""
    return error_response(500, message)


@bp.errorhandler(ValidationError)
def handle_validation_error(error):
    """Handle Marshmallow validation errors."""
    return validation_error(str(error.messages))


@bp.errorhandler(JWTExtendedException)
def handle_jwt_error(error):
    """Handle JWT-related errors."""
    return unauthorized(str(error))


@bp.errorhandler(400)
def handle_bad_request(error):
    """Handle 400 errors."""
    return bad_request()


@bp.errorhandler(401)
def handle_unauthorized(error):
    """Handle 401 errors."""
    return unauthorized()


@bp.errorhandler(403)
def handle_forbidden(error):
    """Handle 403 errors."""
    return forbidden()


@bp.errorhandler(404)
def handle_not_found(error):
    """Handle 404 errors."""
    return not_found()


@bp.errorhandler(405)
def handle_method_not_allowed(error):
    """Handle 405 errors."""
    return method_not_allowed()


@bp.errorhandler(500)
def handle_internal_server_error(error):
    """Handle 500 errors."""
    return internal_server_error()
